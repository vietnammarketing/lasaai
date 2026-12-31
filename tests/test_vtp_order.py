import tempfile
import time
import unittest
from datetime import datetime
from unittest.mock import patch

from backend.scripts import crm_vtp_order as vtp

so = vtp.so
OrderError = vtp.OrderError


def line(qty, unit="Đôi", name="Giày bảo hộ A"):
    return {"code": "A", "quantity": float(qty), "unit": unit, "name": name}


def saved(**kw):
    base = dict(id="1", number="VTP0001234", tracking="161300000001", order_code="", warehouse="HN", lines=[line(3)], total=1.0,
                province="Hà Nội", ward="Phường Đại Kim", receiver="A", phone="09", address="30 Đại Từ, Đại Kim, Hà Nội")
    return {**base, **kw}


HEAD = ["STT", "Ngày", "MVĐ", "ĐVVC", "Tên hàng hóa", "Sl", "Sale", "Đơn hàng", "", ""]


class VtpOrderTests(unittest.TestCase):
    def test_package_by_pairs(self):
        for pairs, package, service, weight in ((1, "DƯỚI 10 KG", "07", 2000), (2, "DƯỚI 10 KG", "07", 4000), (3, "TRÊN 10 KG", "06", 6000)):
            plan, ask = vtp.ship_plan({"payer": "sender"}, [line(pairs)], "HCM")
            self.assertEqual((plan["package"], plan["service"][-2:], plan["weight_g"], ask), (package, service, weight, []))
        self.assertEqual(vtp.ship_plan({"payer": "sender"}, [line(3)], "HN")[0]["sender"], "KHO LASA HN (nặng)")
        self.assertEqual(vtp.ship_plan({"payer": "sender"}, [line(1), line(1)], "HCM")[0]["sender"], "LASA HCM")

    def test_ask_when_unclear(self):
        plan, ask = vtp.ship_plan({}, [line(1), line(5, "Cái")], "HN")
        self.assertIsNone(plan["package"])
        self.assertEqual(len(ask), 2)
        self.assertEqual(len(vtp.ship_plan({"payer": "sender"}, [line(2, name="Phin lọc 3M 6001")], "HN")[1]), 1)
        plan, ask = vtp.ship_plan({"payer": "receiver", "package": "DƯỚI 10 KG", "weight_g": 1500}, [line(5, "Cái")], "HN")
        self.assertEqual((plan["weight_g"], ask), (1500, []))
        for bad in ({"payer": "x"}, {"package": "DƯỚI 10 KG"}, {"province": "Hà Nội"}, {"weight_g": -1, "package": "DƯỚI 10 KG"},
                    {"province": "Hà Nội", "ward": "A", "street": "B"}):
            with self.assertRaises(OrderError):
                vtp.check_ship(bad)
        with self.assertRaises(OrderError):
            vtp.ship_plan({}, [line(1)], "KA")

    def test_address_two_versions(self):
        self.assertEqual(vtp.address_notes(saved()), [])
        self.assertEqual(vtp.address_notes(saved(address="1 A, P. Tây Thạnh, TP.HCM", province="Hồ Chí Minh", ward="Phường Tây Thạnh")), [])
        self.assertIn("Hai phiên bản", vtp.address_notes(saved(address="41 ngõ 1 Cầu Bươu, Thanh Liệt, Hà Nội", ward="Phường Sơn Tây"))[0])
        self.assertIn("đang trống", vtp.address_notes(saved(province=""))[0])

    def test_shipment_is_a_write(self):
        base = "https://amisapp.misa.vn/crm/g2/api/business/"
        self.assertTrue(so.is_write("POST", base + "Delivery/Bill/3/9255"))
        self.assertTrue(so.is_write("POST", base + "SaleOrder"))
        for url in ("Delivery/SenderInfos/grid", "Delivery/Services/3", "Delivery/Price/3/9255", "SaleOrder/Grid"):
            self.assertFalse(so.is_write("POST", base + url), url)

    def test_last_look_at_bill(self):
        plan = vtp.ship_plan({"payer": "receiver"}, [line(2)], "HCM")[0]
        body = dict(SaleOrderNumber="VTP1", OrderServiceText="Cam kết sản lượng 07", SenderFullname="LASA HCM ", ProductWeight=4000, FeeOwnerID=2,
                    MoneyCollection=0, ProductLength=5, ProductWidth=5, ProductHeight=5)
        self.assertEqual(vtp.bill_errors(body, plan, "VTP1"), [])
        for k, v in dict(OrderServiceText="CPN Giá hỗ trợ", SenderFullname="Lasa HN", FeeOwnerID=1, MoneyCollection=5000, ProductWeight=0).items():
            self.assertEqual(len(vtp.bill_errors({**body, k: v}, plan, "VTP1")), 1, k)

    def test_month_tab(self):
        tabs = [("THÁNG 1.2026", "1"), ("THÁNG 02.2026", "2"), ("THANGS 6.2026", "6"), ("THÀNG 8 ", "8"), ("THÁNG 11", "11"), ("Tháng 12.2026", "12")]
        for month in (1, 2, 6, 8, 11, 12):
            self.assertEqual(vtp.month_tab(tabs, datetime(2026, month, 5))[1], str(month))
        with self.assertRaises(OrderError):
            vtp.month_tab(tabs, datetime(2026, 9, 1))
        with self.assertRaises(OrderError):
            vtp.sheet_rows("HN", datetime(2027, 1, 2))

    def test_sheet_row(self):
        rows = [HEAD, ["1", "1/12/2026", "111", "viettel", "Ủng", "1", "trinh", "VTP0000761", "Đầu gửi trả cước", ""],
                ["2", "28/12/2026", "", "Viettel", "", "", "", "", "", ""]]
        plan = vtp.sheet_plan(rows, "222", "VTP0001234")
        self.assertEqual((plan["row"], plan["same"], plan["fee_col"], plan["sales"]), (3, [], 8, ["trinh"]))
        self.assertEqual(vtp.sheet_plan(rows, "111", "x")["same"], [2])
        self.assertEqual(vtp.sheet_plan(rows, "x", "vtp0000761 ")["same"], [2])
        with self.assertRaises(OrderError):
            vtp.sheet_plan([["STT", "MVĐ"]], "1", "2")
        values = vtp.sheet_values(datetime(2026, 12, 8), "222", "Giày size 42/1\n+ 43/2", 3.0, "Trang", "VTP0001234", "receiver", 8)
        self.assertEqual(values, ["8/12/2026", "222", "Viettel", "Giày size 42/1 + 43/2", "3", "Trang", "VTP0001234", "Đầu nhận trả phí"])
        self.assertEqual(vtp.same_row(["9", "08/12/2026", *values[1:]], values), [])
        self.assertEqual(len(vtp.same_row(["9", "08/12/2026", "999", *values[2:]], values)), 1)
        with self.assertRaises(OrderError):
            vtp.sheet_values(datetime(2026, 12, 8), "1", "=IMPORT()", 1, "a", "b", "", 8)

    def test_no_double_sheet_row(self):
        rows = [HEAD, ["1", "28/12/2026", "161300000001", "Viettel", "Giày", "3", "Trang", "VTP0001234", "Đầu gửi trả phí", ""]]
        with patch.object(vtp, "sheet_rows", return_value=("b", "Tháng 12", "1", rows)), patch.object(vtp, "paste_row") as paste:
            self.assertTrue(vtp.add_to_sheet(saved(), "Giày", "Trang", "sender")["already"])
        paste.assert_not_called()

    def _save(self, order, **rec_extra):
        """Chạy cmd_save với AMIS giả, trả (kết quả, các bước ghi đã gọi)."""
        called = []
        with tempfile.TemporaryDirectory() as d:
            rec = {"preview_id": "a" * 12, "profile": "user_1", "created_at": time.time() - 60, "order": {}, "form": {}, "duplicates": [],
                   "plan": vtp.ship_plan({"payer": "sender"}, [line(3)], "HN")[0], "saved": {"id": "1", "number": "VTP0001234"}, **rec_extra}
            so.write_record(d, rec)
            args = type("A", (), dict(state_dir=d, preview_id="a" * 12, profile="/x/user_1", item_text="Giày", sale_name="Trang", retry_shipment=False))
            cm = unittest.mock.MagicMock()
            cm.return_value.__enter__.return_value = (None, {"open": False})
            cm.return_value.__exit__.return_value = False
            with patch.object(so, "crm_page", cm), patch.object(so, "read_order", return_value=order), \
                    patch.object(vtp, "create_bill", side_effect=lambda *a: called.append("bill") or {**saved(), "_fee": 1, "_within": ""}), \
                    patch.object(vtp, "write_code", side_effect=lambda p, g, s: called.append("code") or s), \
                    patch.object(vtp, "add_to_sheet", side_effect=lambda *a: called.append("sheet") or {"tab": "T", "rows": [2]}), \
                    patch.dict("os.environ", {"LASAAI_TURN_AT": str(time.time() - 30)}):
                return vtp.cmd_save(args), called

    def test_resume_never_repeats_shipment(self):
        self.assertEqual(self._save(saved())[1], ["code", "sheet"])
        out, called = self._save(saved(tracking=""))
        self.assertEqual((out["ok"], called), (True, ["bill", "code", "sheet"]))
        out, called = self._save(saved(tracking=""), ship_started=1.0)
        self.assertEqual((out["ok"], out["shipment"], called), (False, "unclear", []))
        out, called = self._save(saved(tracking="", lines=[line(4)]))
        self.assertEqual((out["ok"], called), (False, []))

    def test_needs_sale_confirmation(self):
        with self.assertRaises(OrderError):
            self._save(saved(), created_at=time.time())
        with self.assertRaises(OrderError):
            self._save(saved(), profile="user_2")


if __name__ == "__main__":
    unittest.main()
