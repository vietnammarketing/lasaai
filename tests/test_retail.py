import asyncio
import json
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

from backend import config
from backend.scripts import render_quote_excel as renderer
from backend.services import bhld_service as service


def answer(**kw):
    return dict(dict(status="done", message="Bảng\n\n```\nDạ, tổng 2.308.000 đ đã gồm VAT.\n```", questions=[], customer=None, lines=[],
                     totals=dict(before_vat=None, vat=None, total=None), warnings=["giá mua"], pending=[], suggested_reply=None,
                     quote_payload_json=None), **kw)


def payload(name=""):
    return dict(price_type="retail", customer=dict(name=name), sales=dict(name="TEST"),
                items=[dict(code="WK_166_44", description="Worket ZB-166N\nSize 44", unit="Đôi", quantity=1, vat_rate=.08,
                            crm_retail_price_inc_vat=2308000, price_source="CRM")])


class RetailTests(unittest.TestCase):
    """Khách lẻ: Codex làm hết như các báo giá khác, app không tính tiền hay viết tin Zalo."""

    def run_job(self, text, result):
        job = dict(result=None, status="done", turns=[], thread_id="t", crm_connected=True, skill_id=service.RETAIL)
        with patch.object(service, "_save_jobs"), patch.object(service, "_refresh_crm_status"), \
                patch.object(service, "_run_crm_prelookup") as pre, \
                patch.object(service, "_run_codex_profile_locked", return_value=dict(result)) as codex, \
                patch.object(renderer, "render_quote", return_value=dict(ok=True, files=["t.xlsx"], quote_number="12001")) as export:
            asyncio.run(service._run_job(job, None, reply_text=text))
        pre.assert_not_called()
        self.assertEqual(codex.call_args.args[1], text)
        return job, export

    def test_verbatim(self):
        job, export = self.run_job("2 đôi size 44", answer(suggested_reply="Giao tại <địa chỉ>"))
        export.assert_not_called()
        self.assertEqual(job["result"]["message"], answer()["message"])
        self.assertNotIn("retail", job["result"])
        self.assertEqual(job["result"]["suggested_reply"], "Giao tại <địa chỉ>")

    def test_export_without_name(self):
        job, export = self.run_job("xuất excel", answer(suggested_reply="__EXPORT__", quote_payload_json=json.dumps(payload())))
        export.assert_called_once()
        self.assertEqual(job["result"]["quote_number"], "12001")
        with self.assertRaisesRegex(ValueError, "Thiếu tên khách"):  # nhóm khách khác vẫn bắt buộc có tên
            service._export_payload(json.dumps(payload()), service.DEFAULT_SKILL_ID)

    def test_excel_without_name(self):
        template = config.resolve_lasa_paths()["template_file"]
        with tempfile.TemporaryDirectory() as d, \
                patch.object(renderer, "resolve_lasa_paths", return_value=dict(template_file=template, quotes_month_dir=Path(d))):
            out = renderer.render_quote(dict(service._export_payload(json.dumps(payload()), service.RETAIL), approved=True, export_pdf=False))
            self.assertTrue(out["ok"], out)
            self.assertIn("LASA.KHACH LE", Path(out["files"][0]).name)
            sheet = renderer.load_workbook(out["files"][0]).active
            self.assertFalse(sheet["B8"].value)
            self.assertEqual(sheet["Z17" if sheet["A17"].value == 1 else "Z16"].value, 2308000)

    def test_rules(self):
        dev = service._developer_instructions(dict(skill_id=service.RETAIL, request="x", handover={}, crm_connected=True, crm_profile_dir="/p"))
        for part in ("giá đã gồm VAT, giữ đúng giá CRM", "tin nhắn Zalo", "crm_lookup.py", '"price_type": "retail"'):
            self.assertIn(part, dev)
        self.assertLess(len(dev.encode()), 120_000)


if __name__ == "__main__":
    unittest.main()
