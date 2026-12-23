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
        for change in (dict(questions=["Size?"]),dict(pending=["VAT"]),dict(status="need_info"),
                       dict(totals=dict(total=1,before_vat=50000,vat=4000))):
            result = dict(preview(), **change)
            self.assertIsNone(service._prepare_quote(result))
            self.assertIsNone(result["suggested_reply"])
        self.assertFalse(renderer.render_quote(sample())["ok"])

    def test_approval(self):
        result = preview()
        payload = service._prepare_quote(result)
        action = result["suggested_reply"]
        job = dict(result=result, _quote_payload=payload, status="done", turns=[], thread_id="test")
        with self.assertRaises(ValueError):
            asyncio.run(service.reply_job(job,action+" sửa giá"))
        with patch.object(service,"_save_jobs"), patch.object(renderer,"render_quote",return_value=dict(ok=True,files=["test.pdf"],quote_number="01001")) as export:
            asyncio.run(service._run_job(job,None,reply_text=action))
            export.assert_called_once()
            self.assertEqual(export.call_args.args[0],dict(payload,approved=True))
            self.assertEqual(job["result"]["quote_number"],"01001")
            with self.assertRaises(ValueError):
                asyncio.run(service.reply_job(job,action))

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
