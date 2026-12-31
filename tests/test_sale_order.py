import json
import os
import tempfile
import time
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from backend.scripts import crm_sale_order as so
from backend.services import bhld_service as service


def order(**kw):
    return {"customer_code": "KH1", "warehouse": "HCM", "items": [{"code": "A_40", "quantity": 5}], **kw}


def form(**kw):
    base = dict(customer="CÔNG TY A", warehouse="HCM", unit="LASA HỒ CHÍ MINH", order_date="28/12/2026", deadline="28/12/2026",
                delivery_method=so.KHO_GIAO, receiver="Anh B", phone="09", address="HCM", note_sale="", note_accounting="",
                lines=[dict(code="A_40", stock="HCM", quantity=5.0, price_after_tax=1000000.0, total=5000000.0, available=9.0)],
                total=5000000.0, current_debt=1.0, missing_required=[])
    return {**base, **kw}


class SaleOrderTests(unittest.TestCase):
    def test_rules(self):
        self.assertEqual(so.default_deadline(datetime(2026, 12, 31, 11, 59)), "31/12/2026")
        self.assertEqual(so.default_deadline(datetime(2026, 12, 31, 12, 0)), "01/01/2027")
        self.assertEqual(so.default_delivery(4_000_000), so.KHO_GIAO)
        self.assertEqual(so.default_delivery(3_999_999), so.KHACH_LAY)
        self.assertEqual(so.money("1.780.650,5"), 1780650.5)
        self.assertEqual(so.money(""), 0)
        self.assertEqual(so.vn_number(1700000), "1700000")
        self.assertEqual(so.vn_number(2.5), "2,5")

    def test_input(self):
        self.assertEqual(so.check_order(order(warehouse="hn"))["warehouse"], "HN")
        bad = [order(warehouse="TP"), order(customer_code=""), order(items=[]), order(items=[{"code": "A", "quantity": 0}]),
               order(items=[{"code": "A", "quantity": 1}] * 2), order(items=[{"code": "A", "quantity": 1, "price": 5}]),
               order(deadline="2026-12-28"), order(delivery_method="Bay"), order(ghi_chu="x")]
        for raw in bad:
            with self.assertRaises(so.OrderError):
                so.check_order(raw)

    def test_form_mismatch(self):
        want = so.check_order(order(deadline="28/12/2026", delivery_method=so.KHO_GIAO))
        self.assertEqual(so.check_form(want, form()), [])
        line = form()["lines"][0]
        for wrong in (form(unit="LASA HÀ NỘI"), form(warehouse="HN"), form(deadline="29/12/2026"), form(total=1.0),
                      form(lines=[{**line, "quantity": 4.0}]), form(lines=[{**line, "stock": "HN"}]), form(lines=[])):
            self.assertTrue(so.check_form(want, wrong))

    def test_preview_blocks_writes(self):
        api = "https://amisapp.misa.vn/crm/g2/api/business/"
        for method, path in (("POST", "SaleOrder"), ("POST", "SaleOrder?x=1"), ("PUT", "SaleOrder/9"), ("DELETE", "SaleOrder/9"),
                             ("POST", "SaleOrder/9"), ("POST", "SaleOrder/SaveData"), ("POST", "Account")):
            self.assertTrue(so.is_write(method, api + path), (method, path))
        for path in ("SaleOrder/Grid", "SaleOrder/summary", "productLedger/Paging", "SaleOrder/FormDataNew/SaleOrder/37/4", "Product/GetPriceBookByAccountID"):
            self.assertFalse(so.is_write("POST", api + path), path)

    def test_fingerprint(self):
        self.assertEqual(so.fingerprint(form()), so.fingerprint(form(current_debt=9.0)))
        self.assertNotEqual(so.fingerprint(form()), so.fingerprint(form(total=1.0)))
        self.assertNotEqual(so.fingerprint(form()), so.fingerprint(form(address="HN")))

    def test_pdf_name(self):
        saved = dict(number="0002575", date="14/12/2026", customer="Vĩnh Mộc")
        self.assertEqual(so.pdf_name(saved, "", False), "2026.1214 - XHĐ - 2575 - VĨNH MỘC.pdf")
        self.assertEqual(so.pdf_name(saved, "a/b", True), "2026.1214 - XHĐ - 2575 - A B - CG.pdf")

    def test_save_needs_approval_in_later_turn(self):
        with tempfile.TemporaryDirectory() as d:
            now = time.time()
            rec = dict(preview_id="0" * 12, profile="user_1", created_at=now, order={}, duplicates=[],
                       form=form(order_date=datetime.fromtimestamp(now, so.VN).strftime("%d/%m/%Y")))

            def attempt(turn, profile="user_1", **kw):
                so.write_record(d, {**rec, **kw})
                with patch.dict(os.environ, {"LASAAI_TURN_AT": turn}):
                    return so.load_approved(d, "0" * 12, profile, now)

            self.assertEqual(attempt(str(now + 5))["preview_id"], "0" * 12)
            cases = [dict(turn=str(now - 5)), dict(turn=""), dict(turn=str(now + 5), profile="user_2"),
                     dict(turn=str(now + 5), saved={"number": "1"}), dict(turn=str(now + 5), save_started=now),
                     dict(turn=str(now + 5), form=form(order_date="01/01/2020"))]
            for case in cases:
                with self.assertRaises(so.OrderError):
                    attempt(**case)
            for pid in ("../x", "1" * 12):
                with self.assertRaises(so.OrderError):
                    so.load_approved(d, pid, "user_1", now)

    def test_duplicates_and_saved_check(self):
        o = dict(customer="công ty a", date="28/12/2026", total=5000000.0)
        self.assertEqual(so.same_orders([o, {**o, "total": 1.0}, {**o, "date": "27/12/2026"}], "CÔNG TY A", 5000000, "28/12/2026"), [o])
        saved = dict(form(), date="28/12/2026")
        self.assertEqual(so.check_saved(form(), saved), [])
        self.assertTrue(so.check_saved(form(), {**saved, "total": 1.0}))
        self.assertTrue(so.check_saved(form(), {**saved, "lines": []}))

    def test_service_flow(self):
        job = dict(id="x", skill_id=service.ORDER, request="Lên đơn", owner_id=1, crm_connected=True, crm_profile_dir="/tmp/user_1", started_at=5)
        self.assertTrue(service._codex_only(job))
        self.assertFalse(service._is_quote(job))
        with patch.object(service, "LIVE_LOCKED", False):
            text = service._developer_instructions(job)
        self.assertIn("crm_sale_order.py", text)
        self.assertIn("preview_id", text)
        self.assertNotIn("Yêu cầu:\nLên đơn", text)


    def test_live_lock(self):
        self.assertTrue(so.LIVE_LOCKED)
        for cmd in ("preview", "save", "pdf", "attach", "sheet"):
            with self.assertRaises(so.OrderError):
                so.check_lock(cmd)
        so.check_lock("orders")
        for skill in (service.ORDER, service.VTP_ORDER, "lasa-tao-khach-hang-moi-crm", "lasa-bao-gia-khach-le"):
            job = dict(id="x", skill_id=skill, request="r", handover={}, owner_id=1, crm_connected=True, crm_profile_dir="/tmp/user_1")
            text = service._first_prompt(job)
            self.assertIn("ĐANG KHÓA THAO TÁC THẬT", text)
            self.assertNotIn("--preview-id", text)
        self.assertIn("ĐANG KHÓA THAO TÁC THẬT", service._reply_prompt("ok"))


if __name__ == "__main__":
    unittest.main()
