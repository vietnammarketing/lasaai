import asyncio
import json
import tempfile
import unittest
import zipfile
from datetime import date
from pathlib import Path
from unittest.mock import patch

from backend import config
from backend.services import bhld_service as service
from backend.scripts import render_quote_excel as renderer
from backend.scripts.quote_validation import validate


def sample():
    return dict(price_type="retail", customer={"name":"TEST"}, sales={"name":"TEST"},
                items=[dict(code="A", description="TEST Size 40", unit="Đôi", quantity=2,
                            vat_rate=.08, crm_retail_price_inc_vat=27000, price_source="CRM")])


def preview():
    return dict(status="done", message="Bảng sơ bộ", customer="TEST", questions=[], pending=[],
                lines=[dict(code="A", name="TEST Size 40", quantity=2, unit="Đôi", unit_price=25000, amount=50000, note="")],
                totals=dict(before_vat=50000, vat=4000, total=54000), quote_payload_json=json.dumps(sample()))


class QuoteTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)

    def test_number(self):
        day = date(2027,1,1)
        folder = self.folder/"02. BÁO GIÁ NĂM 2027"/"T01.2027"
        folder.mkdir(parents=True)
        with patch.dict(config.ENV, LASA_QUOTES_ROOT=str(self.folder)):
            self.assertEqual(config.quote_month_dir(day),folder)
        self.assertEqual(renderer._next_quote_number(folder,day),"01001")
        (folder/"bad.pdf").touch()
        with self.assertRaises(ValueError):
            renderer._next_quote_number(folder,day)
        for name in ["BÁO GIÁ SỐ 01015 NHAP.pdf","BAO GIA SO 01015.xlsx","BAO GIA SO 01999.txt"]:
            (folder/name).touch()
        self.assertEqual(renderer._next_quote_number(folder,day),"01016")
        (folder/"BAO GIA SO 01999.pdf").touch()
        with self.assertRaises(ValueError):
            renderer._next_quote_number(folder,day)

    def test_validation(self):
        for key in ("vat_rate","quantity","unit","code","price_source","crm_retail_price_inc_vat"):
            data = sample()
            del data["items"][0][key]
            with self.assertRaises(ValueError):
                validate(data)
        self.assertFalse(renderer.render_quote(sample())["ok"])

    def test_commercial_export_price(self):
        """Khách thương mại: chặn xuất bằng giá bán lẻ, nhận giá thương mại đã duyệt trước VAT."""
        retail = json.dumps(sample())
        self.assertEqual(service._export_payload(retail)["price_type"], "retail")
        with self.assertRaisesRegex(ValueError, "giá thương mại đã duyệt"):
            service._export_payload(retail, service.COMMERCIAL)
        data = dict(sample(), price_type="commercial")
        with self.assertRaisesRegex(ValueError, "Thiếu giá thương mại"):
            service._export_payload(json.dumps(data), service.COMMERCIAL)
        data["items"][0].update(approved_sell_price_ex_vat=337000, crm_retail_price_inc_vat=None)
        self.assertEqual(service._export_payload(json.dumps(data), service.COMMERCIAL)["price_type"], "commercial")

    def test_exact_price(self):
        """Mặc định file làm tròn theo mẫu; sale yêu cầu giữ giá thì in đúng giá gốc."""
        data = dict(sample(), price_type="commercial")
        data["items"][0].update(quantity=4, approved_sell_price_ex_vat=710800, crm_retail_price_inc_vat=None)
        self.assertEqual(validate(data), 3071520)
        self.assertEqual(validate(dict(data, keep_exact_price=True)), 3070656)
        self.assertEqual(validate(dict(data, keep_exact_price="false")), 3071520)
        raw = json.dumps(dict(data, keep_exact_price=True))
        for skill in (service.COMMERCIAL, "lasa-bao-gia-khach-truc-tiep"):
            self.assertTrue(service._export_payload(raw, skill)["keep_exact_price"])
            rules = service._codex_quote_rules(skill, config.resolve_lasa_paths())
            self.assertIn("keep_exact_price", rules)
            self.assertIn("LUÔN dùng đúng giá gốc", rules)
        rules = service._codex_quote_rules(service.RETAIL, config.resolve_lasa_paths())
        self.assertNotIn("keep_exact_price", rules)
        template = next(p for p in (config.ROOT_DIR/"DATA_AI").glob("00*/02*/03*CHUNG.xlsx") if not p.name.startswith("~$"))
        with patch.object(renderer, "resolve_lasa_paths", return_value=dict(template_file=template, quotes_month_dir=self.folder)):
            for exact, formula in ((False, "=IF(O16>100000"), (True, "=ROUND(O16,0)")):
                # render_quote tự so tổng in trên PDF với tổng tính được
                result = renderer.render_quote(dict(data, approved=True, export_pdf=True, keep_exact_price=exact))
                self.assertTrue(result["ok"], result)
                self.assertTrue(result["pdf_path"])
                self.assertTrue(renderer.load_workbook(result["xlsx_path"]).active["H16"].value.startswith(formula))

    def test_codex_export(self):
        """Báo giá trực tiếp: Codex làm hết, message giữ nguyên, app chỉ xuất khi Codex báo."""
        def run(text, *answers, old=None):
            job = dict(result=dict(preview(), message="Bảng sơ bộ"), status="done", turns=[], thread_id="t",
                       crm_connected=True, skill_id="lasa-bao-gia-khach-truc-tiep", _quote_payload=old)
            with patch.object(service, "_save_jobs"), patch.object(service, "_refresh_crm_status"), \
                    patch.object(service, "_run_crm_prelookup") as pre, \
                    patch.object(service, "_run_codex_profile_locked", side_effect=[dict(x) for x in answers]) as codex, \
                    patch.object(renderer, "render_quote", return_value=dict(ok=True, files=["t.xlsx"], quote_number="01001")) as export:
                asyncio.run(service._run_job(job, None, reply_text=text))
                pre.assert_not_called()
                self.assertEqual(codex.call_count, len(answers))
            return job, export
        empty = dict(preview(), message="", suggested_reply="__EXPORT__", quote_payload_json=None)
        # Trả lời thường: giữ nguyên message, không xuất
        job, export = run("5 đôi", dict(preview(), message="Câu trả lời của Codex", suggested_reply=None))
        export.assert_not_called()
        self.assertEqual(job["result"]["message"], "Câu trả lời của Codex")
        # Có tín hiệu và dữ liệu: xuất, giữ câu trả lời của Codex + số báo giá
        job, export = run("xuất excel", dict(preview(), message="Đã xuất.\n\nTổng 54.000 đ", suggested_reply="__EXPORT__"))
        export.assert_called_once()
        self.assertFalse(export.call_args.args[0]["export_pdf"])
        self.assertTrue(job["result"]["message"].startswith("Đã xuất.\n\nTổng 54.000 đ\n\n"))
        self.assertEqual(job["result"]["files"], ["t.xlsx"])
        # Gợi ý câu tiếp theo do Codex viết: giữ nguyên, tách khỏi tín hiệu xuất
        job, export = run("5 đôi", dict(preview(), status="need_info", suggested_reply="Giao tại <địa chỉ>"))
        self.assertEqual(job["result"]["suggested_reply"], "Giao tại <địa chỉ>")
        job, export = run("xuất excel", dict(preview(), suggested_reply="__EXPORT__ Soạn tin nhắn gửi khách"))
        export.assert_called_once()
        self.assertEqual(job["result"]["suggested_reply"], "Soạn tin nhắn gửi khách")
        # Thiếu dữ liệu: hỏi Codex gửi lại một lần rồi xuất
        job, export = run("xuất pdf", empty, dict(preview(), suggested_reply="__EXPORT_PDF__"))
        export.assert_called_once()
        self.assertTrue(export.call_args.args[0]["export_pdf"])
        # Vẫn thiếu: báo lỗi rõ, không im lặng và không xuất dữ liệu cũ
        job, export = run("xuất excel", empty, empty, old=sample())
        export.assert_not_called()
        self.assertEqual(job["status"], "error")
        self.assertIn("Chưa xuất được file", job["error"])
        # Codex còn hỏi: không xuất
        job, export = run("xuất luôn", dict(preview(), status="need_info", message="Cần VAT?", suggested_reply="__EXPORT__"))
        export.assert_not_called()
        self.assertEqual(job["result"]["message"], "Cần VAT?")

    def test_sale_text_verbatim(self):
        """Lời sale tới Codex nguyên văn; skill và môi trường đi riêng qua developer_instructions."""
        text = "Báo giá\n- Khách hàng: Công ty a chi son\n  + hs 623 \"size 40\" 😀"
        job = dict(id="x", skill_id="lasa-bao-gia-khach-truc-tiep", request=text, handover={}, attachments=[], turns=[],
                   status="queued", crm_connected=False, crm_profile_dir="/p")
        for reply, want in ((None, text), ("xuất excel", "xuất excel")):
            with patch.object(service, "_save_jobs"), patch.object(service, "_refresh_crm_status"), \
                    patch.object(service, "_run_codex_profile_locked", return_value=dict(preview(), suggested_reply=None)) as codex:
                asyncio.run(service._run_job(job, None, reply_text=reply))
            self.assertEqual(codex.call_args.args[1], want)
        cmd = service._build_cmd(job, Path("o"))
        dev = next(a for a in cmd if a.startswith("developer_instructions="))
        import tomllib
        dev = tomllib.loads(dev)["developer_instructions"]
        self.assertNotIn("a chi son", dev)
        self.assertNotIn("chưa bàn giao", dev)
        for part in ("quote_payload_json", "crm_lookup.py", "# Báo giá khách sử dụng trực tiếp LASA"):
            self.assertIn(part, dev)
        self.assertLess(len(dev.encode()), 120_000)  # giới hạn một tham số lệnh trên Linux
        self.assertFalse(any("developer_instructions" in a for a in service._build_cmd(dict(job, thread_id="t"), Path("o"))))

    def test_skills(self):
        with patch.object(service, "resolve_lasa_paths", return_value=config.resolve_lasa_paths()):
            for skill in service.list_business_skills():
                job = dict(skill_id=skill["id"],request="test",handover={})
                self.assertEqual("quote_payload_json" in service._first_prompt(job),service._is_quote(job))

    def test_export(self):
        template = next(p for p in (config.ROOT_DIR/"DATA_AI").glob("00*/02*/03*CHUNG.xlsx") if not p.name.startswith("~$"))
        image = self.folder/"image.jpeg"
        with zipfile.ZipFile(template) as z:
            image.write_bytes(z.read("xl/media/image3.jpeg"))
        with patch.object(renderer,"resolve_lasa_paths",return_value=dict(template_file=template,quotes_month_dir=self.folder)):
            data = dict(sample(), approved=True)
            lock = self.folder/".lasa-quote.lock"
            lock.mkdir()
            self.assertFalse(renderer.render_quote(data)["ok"])
            lock.rmdir()
            item = data["items"][0]
            for count in (1,7,8,12):
                data["items"] = [dict(item,image_path=str(image))]+[dict(item,vat_rate=.1,approved_sell_price_ex_vat=30000)]*(count-1)
                result = renderer.render_quote(data)
                self.assertTrue(result["ok"],result)
                self.assertEqual(result["embedded_images"],1)
                self.assertEqual(result["pages"],1)
                sheet = renderer.load_workbook(result["xlsx_path"]).active
                delta = max(0,count-7)
                self.assertEqual(sheet[f"A{30+delta}"].value,f"=L{29+delta}")
                self.assertEqual(sheet[f"A{33+delta}"].value,f"=L{40+delta}")
                self.assertIn(f"B{23+delta}:H{23+delta}",str(sheet.merged_cells))
