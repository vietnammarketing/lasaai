import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from backend.scripts import crm_lookup as L


class CrmSearchTests(unittest.TestCase):
    def test_not_searched_is_error(self):
        """Trang chậm, chưa tìm được: phải báo lỗi, không được trả "ok, 0 dòng"."""
        page = MagicMock()
        with patch.object(L, "_run_grid_search", return_value=False) as run:
            res = L._search_on_page(page, "customer", "A CHI SON")
        self.assertEqual(run.call_count, 2)
        page.reload.assert_called_once()
        self.assertFalse(res["ok"])
        self.assertIn("CHƯA tìm được", res["error"])

    def test_really_empty(self):
        page = MagicMock()
        page.evaluate.return_value = {"headers": [], "rows": []}
        with patch.object(L, "_run_grid_search", return_value=True):
            res = L._search_on_page(page, "customer", "Công ty a chi son")
        self.assertTrue(res["ok"])
        self.assertIn("tên riêng", res["note"])

    def test_match_response_of_query(self):
        def resp(url, body, method="POST"):
            return SimpleNamespace(url=url, request=SimpleNamespace(method=method, post_data=body))
        grid = "https://amisapp.misa.vn/crm/g2/api/business/Account/Grid"
        self.assertTrue(L._is_grid_response(resp(grid, '{"v":"Cổ phần a"}'), "CỔ PHẦN A"))
        self.assertTrue(L._is_grid_response(resp(grid, '{"v":"C\\u1ed5"}'), "Cổ"))
        self.assertFalse(L._is_grid_response(resp(grid, '{"v":""}'), "Cổ"))
        self.assertFalse(L._is_grid_response(resp(grid.replace("Grid", "summary"), '{"v":"Cổ"}'), "Cổ"))


if __name__ == "__main__":
    unittest.main()
