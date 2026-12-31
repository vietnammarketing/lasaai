#!/usr/bin/env python3
"""LASAAI — Script Python cố định xuất báo giá Excel & PDF theo mẫu chuẩn LASA.

Mục tiêu:
- Tối ưu credit Codex CLI (Codex chỉ chuẩn bị dữ liệu JSON nghiệp vụ, không phải tự code openpyxl mỗi lần).
- Bảo toàn 100% biểu mẫu gốc LASA: Logo (image1), Dấu đỏ + Chữ ký (image2), font Times New Roman,
  công thức làm tròn cột H/I, bảng hạch toán nội bộ cột K–Z ngoài vùng in, và vùng in A–J.
- Tự động cấp số báo giá kế tiếp (MMSSS) theo thư mục tháng, đặt tên file không dấu chuẩn LASA.
- Tự động xuất PDF vùng in A–J chạy ngầm 100% bằng `libreoffice-headless` (KHÔNG gọi Microsoft Excel desktop).

Cách gọi:
  python3 backend/scripts/render_quote_excel.py --input /tmp/quote_payload.json
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unicodedata
import warnings
import xml.etree.ElementTree as ET
import zipfile
from copy import copy
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

warnings.filterwarnings("ignore", category=UserWarning, module="openpyxl")

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from openpyxl import load_workbook  # noqa: E402
from openpyxl.cell.cell import MergedCell  # noqa: E402
from openpyxl.cell.rich_text import CellRichText, TextBlock  # noqa: E402
from openpyxl.cell.text import InlineFont  # noqa: E402
from backend.config import resolve_lasa_paths  # noqa: E402

PAYMENT_MAP = {
    "3.1": "=L29",
    "3.2": "=L30",
    "3.3": "=L31",
    "3.4": "=L32",
    "3.5": "=L33",
    "3.6": "=L34",
    "3.7": "=L35",
    "3.8": "=L36",
    "3.9": "=L37",
    "3.10": "=L38",
}

DELIVERY_MAP = {
    "5.1": "=L40",
    "5.2": "=L41",
    "5.3": "=L42",
    "5.4": "=L43",
    "5.5": "=L44",
}

NS_XDR = "http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing"
NS_A = "http://schemas.openxmlformats.org/drawingml/2006/main"
NS_R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS_REL = "http://schemas.openxmlformats.org/package/2006/relationships"
NS_CT = "http://schemas.openxmlformats.org/package/2006/content-types"

ET.register_namespace("xdr", NS_XDR)
ET.register_namespace("a", NS_A)
ET.register_namespace("r", NS_R)


def _strip_accents_upper(text: str) -> str:
    s = (text or "").replace("đ", "d").replace("Đ", "D")
    s = unicodedata.normalize("NFD", s)
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    s = re.sub(r"[^A-Za-z0-9().\- ]+", " ", s)
    s = re.sub(r"\s+", " ", s).strip().upper()
    return s or "KHACH HANG"


def _find_soffice() -> Optional[str]:
    env_bin = os.environ.get("LIBREOFFICE_BIN", "").strip()
    candidates = [
        env_bin,
        str(Path.home() / ".cache/codex-runtimes/codex-primary-runtime/dependencies/bin/override/soffice"),
        str(
            Path.home()
            / ".cache/codex-runtimes/codex-primary-runtime/dependencies/native/libreoffice-headless/libreoffice/LibreOfficeDev.app/Contents/MacOS/soffice"
        ),
        shutil.which("soffice") or "",
        shutil.which("libreoffice") or "",
        "/Applications/LibreOffice.app/Contents/MacOS/soffice",
    ]
    for c in candidates:
        if c and Path(c).is_file():
            return c
    return None


def _numbered_files(folder, day):
    pattern = re.compile(r"\bBAO\s*GIA\s*SO\s*[-.]?\s*(" + day.strftime("%m") + r"\d{3})(?!\d)")
    files = {}
    seen = False
    for path in folder.iterdir():
        if path.name.startswith(("~$", "._")) or path.suffix.lower() not in {".xlsx", ".xls", ".xlsm", ".xlsb", ".pdf"}:
            continue
        seen = True
        match = pattern.search(_strip_accents_upper(path.stem))
        if match:
            files.setdefault(match[1], set()).add(path)
    if seen and not files:
        raise ValueError("Không nhận diện được số báo giá trong thư mục tháng")
    return files


def _next_quote_number(folder, day):
    last = max(_numbered_files(folder, day), default=day.strftime("%m000"))
    if last.endswith("999"):
        raise ValueError("Tháng đã dùng hết 999 số báo giá")
    return f"{int(last)+1:05d}"


def _read_image_size(path: Path) -> tuple[int, int]:
    """Đọc kích thước (width, height) của PNG/JPEG thuần Python (không cần Pillow)."""
    data = path.read_bytes()
    # PNG
    if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) >= 24:
        w, h = struct.unpack(">II", data[16:24])
        return max(w, 1), max(h, 1)
    # JPEG
    if data[:2] == b"\xff\xd8":
        i = 2
        n = len(data)
        while i < n - 9:
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                h, w = struct.unpack(">HH", data[i + 5 : i + 9])
                return max(w, 1), max(h, 1)
            if marker in (0xD8, 0xD9, 0x01) or (0xD0 <= marker <= 0xD7):
                i += 2
                continue
            seg_len = struct.unpack(">H", data[i + 2 : i + 4])[0]
            i += 2 + max(seg_len, 2)
    return 400, 400


def _build_pic_anchor(
    pic_id: int,
    name: str,
    rid: str,
    col_idx: int,
    row_idx: int,
    img_w: int,
    img_h: int,
    cell_w_emu: int = 1_100_000,
    cell_h_emu: int = 720_000,
) -> ET.Element:
    """Tạo twoCellAnchor căn giữa ảnh sản phẩm trong ô E{row_idx+1}, giữ đúng tỷ lệ."""
    pad = 45_000
    avail_w = max(cell_w_emu - 2 * pad, 200_000)
    avail_h = max(cell_h_emu - 2 * pad, 200_000)
    scale = min(avail_w / img_w, avail_h / img_h)
    draw_w = int(img_w * scale)
    draw_h = int(img_h * scale)
    off_x = max(pad, (cell_w_emu - draw_w) // 2)
    off_y = max(pad, (cell_h_emu - draw_h) // 2)

    anc = ET.Element(f"{{{NS_XDR}}}twoCellAnchor", {"editAs": "oneCell"})
    frm = ET.SubElement(anc, f"{{{NS_XDR}}}from")
    ET.SubElement(frm, f"{{{NS_XDR}}}col").text = str(col_idx)
    ET.SubElement(frm, f"{{{NS_XDR}}}colOff").text = str(off_x)
    ET.SubElement(frm, f"{{{NS_XDR}}}row").text = str(row_idx)
    ET.SubElement(frm, f"{{{NS_XDR}}}rowOff").text = str(off_y)

    to = ET.SubElement(anc, f"{{{NS_XDR}}}to")
    ET.SubElement(to, f"{{{NS_XDR}}}col").text = str(col_idx)
    ET.SubElement(to, f"{{{NS_XDR}}}colOff").text = str(off_x + draw_w)
    ET.SubElement(to, f"{{{NS_XDR}}}row").text = str(row_idx)
    ET.SubElement(to, f"{{{NS_XDR}}}rowOff").text = str(off_y + draw_h)

    pic = ET.SubElement(anc, f"{{{NS_XDR}}}pic")
    nv = ET.SubElement(pic, f"{{{NS_XDR}}}nvPicPr")
    ET.SubElement(nv, f"{{{NS_XDR}}}cNvPr", {"id": str(pic_id), "name": name})
    c_nv_pic = ET.SubElement(nv, f"{{{NS_XDR}}}cNvPicPr")
    ET.SubElement(c_nv_pic, f"{{{NS_A}}}picLocks", {"noChangeAspect": "1"})

    blip_fill = ET.SubElement(pic, f"{{{NS_XDR}}}blipFill")
    ET.SubElement(blip_fill, f"{{{NS_A}}}blip", {f"{{{NS_R}}}embed": rid})
    stretch = ET.SubElement(blip_fill, f"{{{NS_A}}}stretch")
    ET.SubElement(stretch, f"{{{NS_A}}}fillRect")

    sp_pr = ET.SubElement(pic, f"{{{NS_XDR}}}spPr")
    xfrm = ET.SubElement(sp_pr, f"{{{NS_A}}}xfrm")
    ET.SubElement(xfrm, f"{{{NS_A}}}off", {"x": "0", "y": "0"})
    ET.SubElement(xfrm, f"{{{NS_A}}}ext", {"cx": str(draw_w), "cy": str(draw_h)})
    prst = ET.SubElement(sp_pr, f"{{{NS_A}}}prstGeom", {"prst": "rect"})
    ET.SubElement(prst, f"{{{NS_A}}}avLst")

    ET.SubElement(anc, f"{{{NS_XDR}}}clientData")
    return anc


def _patch_xlsx_drawings(
    template_path: Path,
    saved_xlsx_path: Path,
    item_images: list[tuple[int, Path]],
    stamp_row_delta: int = 0,
) -> None:
    """Khôi phục nguyên vẹn Logo (rId1) + Dấu đỏ/Chữ ký (rId2) từ file mẫu gốc và chèn ảnh sản phẩm vào cột E."""
    with zipfile.ZipFile(template_path, "r") as z_tpl:
        if "xl/drawings/drawing1.xml" not in z_tpl.namelist():
            return
        tpl_drawing = z_tpl.read("xl/drawings/drawing1.xml")
        tpl_rels = z_tpl.read("xl/drawings/_rels/drawing1.xml.rels")
        logo_bytes = z_tpl.read("xl/media/image1.png") if "xl/media/image1.png" in z_tpl.namelist() else None
        stamp_bytes = z_tpl.read("xl/media/image2.png") if "xl/media/image2.png" in z_tpl.namelist() else None

    # Giữ lại duy nhất 2 anchor gốc: Logo (rId1) và Dấu đỏ + Chữ ký (rId2)
    root = ET.fromstring(tpl_drawing)
    kept_anchors = []
    for anc in list(root):
        blip = anc.find(f".//{{{NS_A}}}blip")
        rid = blip.attrib.get(f"{{{NS_R}}}embed") if blip is not None else None
        if rid in ("rId1", "rId2"):
            if rid == "rId2" and stamp_row_delta != 0:
                for tag in ("from", "to"):
                    node = anc.find(f"{{{NS_XDR}}}{tag}")
                    if node is not None:
                        r_el = node.find(f"{{{NS_XDR}}}row")
                        if r_el is not None and r_el.text:
                            r_el.text = str(int(r_el.text) + stamp_row_delta)
            kept_anchors.append(anc)

    new_root = ET.Element(root.tag, root.attrib)
    for anc in kept_anchors:
        new_root.append(anc)

    # Xây dựng lại rels cho drawing1.xml
    rels_root = ET.Element(f"{{{NS_REL}}}Relationships")
    img_rel_type = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image"
    if logo_bytes:
        ET.SubElement(rels_root, f"{{{NS_REL}}}Relationship", {"Id": "rId1", "Type": img_rel_type, "Target": "../media/image1.png"})
    if stamp_bytes:
        ET.SubElement(rels_root, f"{{{NS_REL}}}Relationship", {"Id": "rId2", "Type": img_rel_type, "Target": "../media/image2.png"})

    extra_media: dict[str, bytes] = {}
    extra_exts: set[str] = {"png"}
    next_rid = 3
    next_pic_id = 100

    for excel_row_1based, img_path in item_images:
        if not img_path or not img_path.is_file():
            continue
        ext = img_path.suffix.lower().lstrip(".")
        if ext == "jpg":
            ext = "jpeg"
        if ext not in ("png", "jpeg"):
            continue
        rid = f"rId{next_rid}"
        media_name = f"xl/media/prod_{next_rid}.{ext}"
        extra_media[media_name] = img_path.read_bytes()
        extra_exts.add(ext)
        ET.SubElement(
            rels_root,
            f"{{{NS_REL}}}Relationship",
            {"Id": rid, "Type": img_rel_type, "Target": f"../media/prod_{next_rid}.{ext}"},
        )
        w, h = _read_image_size(img_path)
        anc = _build_pic_anchor(
            pic_id=next_pic_id,
            name=f"ProductImage_{excel_row_1based}",
            rid=rid,
            col_idx=4,  # Cột E (0-based)
            row_idx=excel_row_1based - 1,
            img_w=w,
            img_h=h,
        )
        new_root.append(anc)
        next_rid += 1
        next_pic_id += 1

    drawing_xml_bytes = ET.tostring(new_root, encoding="utf-8", xml_declaration=True)
    drawing_rels_bytes = ET.tostring(rels_root, encoding="utf-8", xml_declaration=True)

    # Ghi lại file zip hoàn chỉnh giữ nguyên toàn bộ sheet/styles của openpyxl + chèn drawing1
    tmp_out = saved_xlsx_path.with_suffix(".patching.xlsx")
    with zipfile.ZipFile(saved_xlsx_path, "r") as zin, zipfile.ZipFile(tmp_out, "w", zipfile.ZIP_DEFLATED) as zout:
        has_sheet_rels = "xl/worksheets/_rels/sheet1.xml.rels" in zin.namelist()
        sheet_xml_bytes = zin.read("xl/worksheets/sheet1.xml")
        ct_bytes = zin.read("[Content_Types].xml")

        # Đảm bảo sheet1.xml có thẻ <drawing r:id="rIdDrawing1"/>
        sheet_text = sheet_xml_bytes.decode("utf-8")
        if "<drawing " not in sheet_text:
            sheet_text = sheet_text.replace("</worksheet>", f'<drawing xmlns:r="{NS_R}" r:id="rIdDrawing1"/></worksheet>')
            sheet_xml_bytes = sheet_text.encode("utf-8")

        # Đảm bảo sheet1.xml.rels có liên kết tới ../drawings/drawing1.xml
        if has_sheet_rels:
            srels_root = ET.fromstring(zin.read("xl/worksheets/_rels/sheet1.xml.rels"))
        else:
            srels_root = ET.Element(f"{{{NS_REL}}}Relationships")
        drawing_rel_type = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/drawing"
        existing_drawing_rel = any(el.attrib.get("Type") == drawing_rel_type for el in srels_root)
        if not existing_drawing_rel:
            ET.SubElement(
                srels_root,
                f"{{{NS_REL}}}Relationship",
                {"Id": "rIdDrawing1", "Type": drawing_rel_type, "Target": "../drawings/drawing1.xml"},
            )
        srels_bytes = ET.tostring(srels_root, encoding="utf-8", xml_declaration=True)

        # Đảm bảo [Content_Types].xml có png/jpeg và drawing1.xml
        ct_root = ET.fromstring(ct_bytes)
        ext_map = {"png": "image/png", "jpeg": "image/jpeg"}
        existing_exts = {el.attrib.get("Extension", "").lower() for el in ct_root if el.tag.endswith("Default")}
        for ext in extra_exts:
            if ext not in existing_exts and ext in ext_map:
                ET.SubElement(ct_root, f"{{{NS_CT}}}Default", {"Extension": ext, "ContentType": ext_map[ext]})
        existing_parts = {el.attrib.get("PartName", "") for el in ct_root if el.tag.endswith("Override")}
        if "/xl/drawings/drawing1.xml" not in existing_parts:
            ET.SubElement(
                ct_root,
                f"{{{NS_CT}}}Override",
                {
                    "PartName": "/xl/drawings/drawing1.xml",
                    "ContentType": "application/vnd.openxmlformats-officedocument.drawing+xml",
                },
            )
        ct_bytes = ET.tostring(ct_root, encoding="utf-8", xml_declaration=True)

        skip_prefixes = ("xl/drawings/", "xl/media/")
        for item in zin.infolist():
            if item.filename.startswith(skip_prefixes):
                continue
            if item.filename == "xl/worksheets/sheet1.xml":
                zout.writestr(item, sheet_xml_bytes)
            elif item.filename == "xl/worksheets/_rels/sheet1.xml.rels":
                zout.writestr(item, srels_bytes)
            elif item.filename == "[Content_Types].xml":
                zout.writestr(item, ct_bytes)
            else:
                zout.writestr(item, zin.read(item.filename))

        if not has_sheet_rels:
            zout.writestr("xl/worksheets/_rels/sheet1.xml.rels", srels_bytes)

        zout.writestr("xl/drawings/drawing1.xml", drawing_xml_bytes)
        zout.writestr("xl/drawings/_rels/drawing1.xml.rels", drawing_rels_bytes)
        if logo_bytes:
            zout.writestr("xl/media/image1.png", logo_bytes)
        if stamp_bytes:
            zout.writestr("xl/media/image2.png", stamp_bytes)
        for mname, mbytes in extra_media.items():
            zout.writestr(mname, mbytes)

    shutil.move(str(tmp_out), str(saved_xlsx_path))


def _description(cell, text: str):
    """Như mẫu: dòng 1 (tên hàng) theo font đậm của ô, các dòng sau (màu, Size...) chữ thường."""
    first, sep, rest = text.partition("\n")
    if not sep or not rest.strip():
        return text
    f = cell.font
    plain = InlineFont(rFont=f.name, sz=f.sz, b=False, i=f.i, color=f.color)
    return CellRichText(first, TextBlock(plain, "\n" + rest))


def _copy_row_style(ws, src_row: int, dst_row: int, max_col: int = 26) -> None:
    ws.row_dimensions[dst_row].height = ws.row_dimensions[src_row].height or 60
    for c in range(1, max_col + 1):
        s = ws.cell(src_row, c)
        d = ws.cell(dst_row, c)
        if s.has_style:
            d.font = copy(s.font)
            d.fill = copy(s.fill)
            d.border = copy(s.border)
            d.alignment = copy(s.alignment)
            d.number_format = s.number_format


def _export_pdf_headless(xlsx_path: Path, out_dir: Path) -> tuple[Optional[Path], Optional[str]]:
    soffice = _find_soffice()
    if not soffice:
        return None, "Không tìm thấy libreoffice-headless (soffice) để xuất PDF."
    lo_profile = Path(tempfile.mkdtemp(prefix="lo_lasa_"))
    try:
        cmd = [
            soffice,
            "--headless",
            "--norestore",
            "--nolockcheck",
            f"-env:UserInstallation=file://{lo_profile}",
            "--convert-to",
            "pdf",
            "--outdir",
            str(out_dir),
            str(xlsx_path),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
        pdf_path = out_dir / f"{xlsx_path.stem}.pdf"
        if proc.returncode == 0 and pdf_path.is_file():
            return pdf_path, None
        return None, f"soffice thoát mã {proc.returncode}: {(proc.stderr or proc.stdout).strip()[:300]}"
    except Exception as exc:
        return None, str(exc)
    finally:
        shutil.rmtree(lo_profile, ignore_errors=True)


def _write_quote(payload, template_path, quote_date, out_dir, qnum):
    items = payload["items"]
    # Tên file chuẩn LASA (tiếng Việt không dấu)
    customer = payload.get("customer") or {}
    cust_name = (customer.get("name") or payload.get("customer_name") or "").strip()
    cust_slug = _strip_accents_upper(cust_name or "KHACH LE")
    is_draft = bool(payload.get("is_draft", True))
    suffix = " NHAP" if is_draft else ""
    base_name = f"{quote_date.strftime('%d.%m.%Y')}-BAO GIA SO {qnum}- LASA.{cust_slug}{suffix}"
    xlsx_path = out_dir / f"{base_name}.xlsx"

    wb = load_workbook(template_path)
    for other in wb.worksheets[1:]:
        wb.remove(other)
    ws = wb[wb.sheetnames[0]]

    # 1. Điền phần thông tin khách hàng & nhân sự báo giá
    sales = payload.get("sales") or {}
    ws.oddHeader.center.text = None
    ws.row_dimensions[15].height = 36
    ws["B8"] = cust_name
    ws["B9"] = (customer.get("address") or "").strip()
    ws["B10"] = (customer.get("tax_code") or "").strip()
    ws["B11"] = (customer.get("contact") or "").strip()
    phone = (customer.get("phone") or "").strip()
    ws["D11"] = f"DĐ: {phone}" if phone else "DĐ:"
    ws["B12"] = (customer.get("email") or "").strip()

    ws["I8"] = qnum
    ws["I9"] = quote_date
    ws["I10"] = (sales.get("name") or "").strip()
    ws["I11"] = (sales.get("phone") or "").strip()
    ws["I12"] = (sales.get("email") or "").strip()

    # 2. Xử lý số dòng sản phẩm (mẫu có sẵn 7 dòng: R16..R22)
    n_items = len(items)
    first_row = 16
    tpl_slots = 7
    row_delta = max(0, n_items - tpl_slots)
    if row_delta > 0:
        shifted = [str(m) for m in ws.merged_cells.ranges if m.min_row >= 23]
        for area in shifted:
            ws.unmerge_cells(area)
        for row in sorted((i for i in ws.row_dimensions if i >= 23), reverse=True):
            dim = ws.row_dimensions.pop(row)
            dim.index = row + row_delta
            ws.row_dimensions[dim.index] = dim
        ws.insert_rows(first_row + tpl_slots, amount=row_delta)
        from openpyxl.worksheet.cell_range import CellRange
        for area in shifted:
            moved = CellRange(area)
            moved.shift(row_shift=row_delta)
            ws.merge_cells(str(moved))
        for r in range(first_row + tpl_slots, first_row + n_items):
            _copy_row_style(ws, first_row + tpl_slots - 1, r, max_col=26)
            ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=4)

    last_item_row = first_row + max(tpl_slots, n_items) - 1
    total_row = last_item_row + 1
    vat_row = last_item_row + 2
    grand_row = last_item_row + 3

    # Cập nhật công thức tổng nếu có chèn thêm dòng (>7 mặt hàng)
    if row_delta > 0:
        ws[f"I{total_row}"] = f"=SUM(I{first_row}:I{last_item_row})"
        ws[f"I{vat_row}"] = f"=ROUND(SUMPRODUCT(I{first_row}:I{last_item_row},S{first_row}:S{last_item_row}),0)"
        ws[f"I{grand_row}"] = f"=SUM(I{total_row}:I{vat_row})"
        ws[f"P{total_row}"] = f"=SUM(P{first_row}:P{last_item_row})"
        ws[f"P{vat_row}"] = f"=I{total_row}-P{total_row}"
        ws[f"P{grand_row}"] = f"=IF(P{total_row}>0,I{total_row}/P{total_row},\"\")"
        ws[f"S{total_row}"] = (
            f'=SUMPRODUCT(--(V{first_row}:V{last_item_row}="Chốt được"),'
            f"F{first_row}:F{last_item_row},Z{first_row}:Z{last_item_row})"
        )
        ws[f"S{vat_row}"] = f"=I{grand_row}"
    ws.print_area = f"A1:J{40 + row_delta}"
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0 if n_items > 12 else 1
    for row in (25, 27, 29, 37, 38, 39):
        ws[f"R{row + row_delta}"] = None

    # 3. Điền từng dòng sản phẩm
    price_type = (payload.get("price_type") or "retail").lower()
    margin_threshold = "6%" if price_type == "commercial" else "12%"
    item_images: list[tuple[int, Path]] = []
    vat_rates_seen: set[float] = set()

    for idx, it in enumerate(items):
        r = first_row + idx
        ws.row_dimensions[r].hidden = False
        if not ws.row_dimensions[r].height or ws.row_dimensions[r].height < 54:
            ws.row_dimensions[r].height = 64

        qty = it.get("quantity")
        vat = it["vat_rate"]
        if vat is not None:
            vat = float(vat)
            if vat > 1:
                vat = vat / 100.0
            vat_rates_seen.add(vat)

        ws[f"A{r}"] = idx + 1
        ws[f"B{r}"] = _description(ws[f"B{r}"], (it.get("description") or it.get("name") or "").strip())
        ws[f"F{r}"] = qty
        ws[f"G{r}"] = it["unit"].strip()
        ws[f"H{r}"] = f"=ROUND(O{r},0)" if payload.get("keep_exact_price") is True else f"=IF(O{r}>100000,ROUND(O{r},-3),IF(O{r}>=10000,ROUND(O{r},-2),ROUND(O{r},-1)))"
        ws[f"I{r}"] = f"=H{r}*F{r}"
        ws[f"J{r}"] = (it.get("delivery_note") or "").strip() or None

        # Bảng hạch toán nội bộ K..Z
        ws[f"K{r}"] = (it.get("code") or "").strip() or None
        ws[f"L{r}"] = it.get("buy_price_inc_vat")
        ws[f"M{r}"] = f'=IF(X{r}<>"",X{r},IF(AND(L{r}<>"",S{r}<>"",L{r}>0),L{r}/(1+S{r}),""))'
        ws[f"N{r}"] = (
            f'=IF(OR(M{r}="",M{r}<=0),"",IF(Z{r}<>"",IF(S{r}<>"",Z{r}/(1+S{r})/M{r},""),'
            f"IF(M{r}>1000000,1.12,IF(M{r}>=500000,1.15,IF(M{r}>=100000,1.2,IF(M{r}>=50000,1.25,"
            f"IF(M{r}>=20000,1.3,IF(M{r}>=10000,1.35,1.4))))))))"
        )
        approved_ex_vat = it.get("approved_sell_price_ex_vat")
        crm_retail = it.get("crm_retail_price_inc_vat")
        if approved_ex_vat is not None:
            ws[f"Z{r}"] = None
            ws[f"O{r}"] = float(approved_ex_vat)
            ws[f"N{r}"] = f'=IF(AND(ISNUMBER(M{r}),M{r}>0),O{r}/M{r},"")' 
        else:
            ws[f"Z{r}"] = float(crm_retail) if crm_retail is not None else None
            ws[f"O{r}"] = f'=IF(Z{r}<>"",IF(S{r}<>"",Z{r}/(1+S{r}),0),IF(AND(M{r}<>"",N{r}<>""),M{r}*N{r},0))'

        ws[f"P{r}"] = f'=IF(M{r}="","",M{r}*F{r})'
        ws[f"Q{r}"] = (it.get("price_source") or "").strip() or None
        ws[f"R{r}"] = (it.get("price_note") or "").strip() or None
        ws[f"S{r}"] = vat
        ws[f"T{r}"] = f'=IF(OR(M{r}="",H{r}=0),"",I{r}-P{r})'
        ws[f"U{r}"] = (
            f'=IF(H{r}=0,"Chờ giá bán",IF(OR(M{r}="",M{r}=0),"Thiếu giá mua chưa VAT",'
            f'IF((H{r}-M{r})/M{r}<{margin_threshold},"Cảnh báo biên lợi nhuận < {margin_threshold}","Đạt")))'
        )
        ws[f"V{r}"] = (it.get("status_text") or "").strip()
        ws[f"W{r}"] = (it.get("image_source") or "").strip() or None
        ws[f"X{r}"] = it.get("buy_price_ex_vat")
        ws[f"Y{r}"] = (it.get("stock_note") or "").strip() or None

        img_p = (it.get("image_path") or "").strip()
        if img_p:
            image = Path(img_p)
            if not image.is_file() or image.suffix.lower() not in (".jpg", ".jpeg", ".png"):
                raise ValueError(f"Ảnh không hợp lệ cho dòng {idx+1}")
            with image.open("rb") as stream:
                if not stream.read(8).startswith((bytes.fromhex("89504e470d0a1a0a"), bytes.fromhex("ffd8ff"))):
                    raise ValueError("Sai định dạng ảnh")
            item_images.append((r, Path(img_p)))

    # 4. Xóa sạch và ẩn các dòng mẫu dư thừa (nếu < 7 mặt hàng) để không phá merged cells/công thức bên dưới
    if n_items < tpl_slots:
        for r in range(first_row + n_items, first_row + tpl_slots):
            for c in range(1, 27):
                cell = ws.cell(r, c)
                if not isinstance(cell, MergedCell):
                    cell.value = None
            ws.row_dimensions[r].hidden = True

    # 5. Nhãn VAT & ghi chú nội bộ tổng hợp
    if len(vat_rates_seen) == 1:
        pct = int(round(next(iter(vat_rates_seen)) * 100))
        ws[f"B{vat_row}"] = f"VAT {pct}%"
        ws[f"A{grand_row + 2}"] = f"1. Giá trên bao gồm VAT ({pct}%)"
    else:
        ws[f"B{vat_row}"] = "VAT"
        ws[f"A{grand_row + 2}"] = "1. Giá trên đã bao gồm thuế GTGT (VAT) theo từng dòng hàng"

    if payload.get("internal_summary"):
        ws[f"R{grand_row}"] = str(payload["internal_summary"]).strip()

    # 6. Điều khoản thanh toán & giao hàng (mặc định 3.1 từ L29, 5.1 từ L40)
    pay_row = 30 + row_delta
    deliv_row = 33 + row_delta
    pay_val = str(payload.get("payment_term") or "3.1").strip()
    deliv_val = str(payload.get("delivery_term") or "5.1").strip()
    if pay_val in PAYMENT_MAP:
        ref_r = int(PAYMENT_MAP[pay_val][2:]) + row_delta
        ws[f"A{pay_row}"] = f"=L{ref_r}"
    else:
        ws[f"A{pay_row}"] = pay_val
    if deliv_val in DELIVERY_MAP:
        ref_r = int(DELIVERY_MAP[deliv_val][2:]) + row_delta
        ws[f"A{deliv_row}"] = f"=L{ref_r}"
    else:
        ws[f"A{deliv_row}"] = deliv_val

    # Lưu .xlsx và vá lại Logo + Dấu đỏ + Ảnh sản phẩm vào drawing1.xml
    wb.save(xlsx_path)
    wb.close()
    _patch_xlsx_drawings(template_path, xlsx_path, item_images, stamp_row_delta=row_delta)

    # 7. Xuất PDF vùng in A–J chạy ngầm bằng libreoffice-headless (nếu export_pdf != False)
    pdf_path: Optional[Path] = None
    pdf_err: Optional[str] = None
    if payload.get("export_pdf", True):
        pdf_path, pdf_err = _export_pdf_headless(xlsx_path, out_dir)

    files = [str(xlsx_path)]
    if pdf_path:
        files.append(str(pdf_path))

    return {
        "ok": not pdf_err,
        "quote_number": qnum,
        "xlsx_path": str(xlsx_path),
        "pdf_path": str(pdf_path) if pdf_path else None,
        "pdf_error": pdf_err,
        "files": files,
        "item_count": n_items,
        "embedded_images": len(item_images),
    }


def _verify_workbook(path, number, count, images):
    with zipfile.ZipFile(path) as archive:
        drawing = ET.fromstring(archive.read("xl/drawings/drawing1.xml"))
        if len(drawing.findall(".//{*}blip")) != 2 + images:
            raise ValueError("Thiếu logo, dấu hoặc ảnh sản phẩm")
        for name in ("image1.png", "image2.png"):
            if not archive.read("xl/media/" + name):
                raise ValueError("Thiếu ảnh mẫu")
    book = load_workbook(path)
    sheet = book.active
    delta = max(0, count - 7)
    if sheet["I8"].value != number or f"$A$1:$J${40 + delta}" not in str(sheet.print_area) or sheet[f"I{25+delta}"].data_type != "f":
        raise ValueError("Sai số, công thức hoặc vùng in Excel")
    book.close()


def _publish(payload, cancelled):
    from backend.scripts.quote_validation import validate
    total = validate(payload)
    if payload.get("approved") is not True:
        raise ValueError("Chưa duyệt bảng sơ bộ")
    day = datetime.now()
    if payload.get("quote_date"):
        for fmt in ("%d/%m/%Y", "%d.%m.%Y", "%Y-%m-%d"):
            try:
                day = datetime.strptime(payload["quote_date"], fmt)
                break
            except ValueError:
                continue
        else:
            raise ValueError("Ngày báo giá không hợp lệ")
    paths = resolve_lasa_paths(day)
    folder = Path(paths["quotes_month_dir"])
    template = Path(paths["template_file"])
    # Thiếu thư mục thì tạo trong dữ liệu chung. Phải đọc được mẫu (ổ mạng đang nối) để không cấp số
    # trên thư mục rỗng; đã có kho báo giá mà thiếu thư mục năm thì để người phụ trách tạo đúng tên.
    if template.is_file() and not folder.is_dir() and (folder.parent.is_dir() or not folder.parent.parent.exists()):
        folder.mkdir(parents=True, exist_ok=True)
    if not folder.is_dir() or not template.is_file():
        raise ValueError(f"Kiểm tra thư mục {folder} và mẫu {template}")
    lock = folder / ".lasa-quote.lock"
    try:
        lock.mkdir()
    except FileExistsError:
        raise ValueError("Đang có người cấp số, vui lòng thử lại sau")
    try:
        for attempt in range(3):
            number = _next_quote_number(folder, day)
            with tempfile.TemporaryDirectory() as tmp:
                result = _write_quote(payload, template, day, Path(tmp), number)
                if not result["ok"]:
                    raise ValueError(result["pdf_error"])
                sources = [Path(f) for f in result["files"]]
                _verify_workbook(sources[0], number, len(payload["items"]), result["embedded_images"])
                if result["pdf_path"]:
                    import importlib.util
                    runtime = Path.home() / ".cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python"
                    python = sys.executable if importlib.util.find_spec("pypdf") else str(runtime)
                    proc = subprocess.run([python, str(Path(__file__).with_name("check_quote_pdf.py")), result["pdf_path"], number, str(int(total))], capture_output=True, text=True, timeout=45)
                    if proc.returncode:
                        raise ValueError("Không xác minh được PDF: " + proc.stderr[-250:])
                    result["pages"] = int(proc.stdout)
                if cancelled and cancelled():
                    raise ValueError("Đã hủy trước khi lưu")
                if number != _next_quote_number(folder, day):
                    continue
                saved = []
                try:
                    for source in sources:
                        dest = folder / source.name
                        with dest.open("xb") as stream:
                            saved.append(dest)
                            stream.write(source.read_bytes())
                        if dest.read_bytes() != source.read_bytes():
                            raise ValueError("Lỗi xác minh file trên ổ mạng")
                    if _numbered_files(folder, day).get(number) != set(saved):
                        raise ValueError("Phát hiện trùng số khi lưu")
                except Exception:
                    for dest in saved:
                        dest.unlink(missing_ok=True)
                    raise
                result.update(files=list(map(str, saved)), xlsx_path=str(saved[0]), pdf_path=str(saved[1]) if len(saved)>1 else None)
                return result
        raise ValueError("Số báo giá liên tục thay đổi, vui lòng thử lại")
    finally:
        lock.rmdir()


def render_quote(payload, cancelled=None):
    try:
        return _publish(payload, cancelled)
    except Exception as exc:
        return {"ok": False, "error": str(exc), "files": []}


def main() -> None:
    parser = argparse.ArgumentParser(description="Xuất báo giá Excel & PDF theo mẫu LASA")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--input", help="Đường dẫn file JSON dữ liệu báo giá")
    args = parser.parse_args()

    if args.check:
        day = datetime.now()
        folder = Path(resolve_lasa_paths(day)["quotes_month_dir"])
        print(folder, _next_quote_number(folder, day))
        return
    if not args.input:
        parser.error("--input hoặc --check")
    payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
    res = render_quote(payload)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    sys.exit(0 if res.get("ok") else 1)


if __name__ == "__main__":
    main()
