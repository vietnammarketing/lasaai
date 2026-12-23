import asyncio
import unittest
from unittest.mock import patch
from backend.services import bhld_service as service
from backend.services.retail_quote import quick_result, RETAIL


class RetailTests(unittest.TestCase):
    def test_gross(self):
        result = dict(status="need_info", customer="Nguyễn Văn Anh", lines=[
            dict(name="Bộ xe đẩy WypAll L30", code="80585 + 74263", quantity=3, unit="Bộ",
                 price_basis="estimate", buy_gross=3139560, buy_vat_percent=8, vat_percent=8),
            dict(name="Worket ZB-166N", code="ZB-166N", quantity=2, unit="Đôi",
                 price_basis="confirmed", unit_price=2137000, vat_percent=8)],
            customer_question="Anh cho em xin size từng đôi và nơi nhận ạ.", questions=[],pending=[])
        lookup = dict(ok=True, products=[dict(rows=[["WK_166_47","Giày Worket ZB-166N size 47","WORKET","Đôi","2.308.000","8%"]])])
        quick_result(result,lookup)
        self.assertEqual(result["retail"]["projected"],15164922)
        self.assertEqual(result["retail"]["confirmed"],4616000)
        self.assertEqual(result["lines"][0]["amount"],10548922)
        self.assertIsNone(result["totals"]["total"])
        zalo=result["retail"]["zalo"]
        self.assertIn("4.616.000",zalo)
        self.assertIn("Nguyễn Văn Anh",zalo)
        self.assertNotIn("10.548.922",zalo)
        self.assertNotIn("15.164.922",zalo)

    def test_no_price(self):
        result=dict(status="done", lines=[dict(name="Test",code="A",quantity=2,unit="Bộ",price_basis="unknown")])
        quick_result(result)
        self.assertIsNone(result["retail"]["projected"])
        self.assertEqual(result["status"],"need_info")

    def test_image_lookup(self):
        job=dict(skill_id=RETAIL,thread_id="test",crm_connected=True,owner_id=1,crm_profile_dir="test",progress=[])
        with patch.object(service,"_locked_batch_lookup",return_value=dict(ok=True)) as lookup, patch.object(service,"_run_codex_blocking",return_value={}):
            asyncio.run(service._quote_lookup(job,dict(crm_queries=["80585","74263"])))
            lookup.assert_called_once_with(1,"test",[],["80585","74263"])

    def test_trade_bundle(self):
        trade = "lasa-bao-gia-khach-thuong-mai"
        job = dict(skill_id=trade,thread_id="test",crm_connected=True,owner_id=1,crm_profile_dir="test",progress=[],
                   crm_lookup=dict(products=[dict(query="WypAll L30")], customers=["original"],inventory=["original"]))
        with patch.object(service,"_locked_batch_lookup",return_value=dict(ok=True,inventory=[dict(query="extra")])) as lookup, patch.object(service,"_run_codex_blocking",return_value={}) as resume:
            asyncio.run(service._quote_lookup(job,dict(lines=[dict(code="80585 + 74263")],crm_queries=["80585"])))
            lookup.assert_called_once_with(1,"test",[],["80585","74263"])
            self.assertEqual(job["crm_lookup"]["inventory"],["original",dict(query="extra")])
            self.assertEqual(job["crm_lookup"]["customers"],["original"])
            self.assertIn('"price_type": "commercial"',resume.call_args.args[1])
            self.assertNotIn("retail_mode",resume.call_args.args[1])
