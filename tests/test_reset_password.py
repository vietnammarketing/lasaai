import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import reset_password as R
from backend.services import user_service as U


class ResetPasswordTests(unittest.TestCase):
    def run_with(self, args, *typed):
        with patch.object(R.getpass, "getpass", side_effect=typed), patch("builtins.print"):
            return R.main(args)

    def test_reset(self):
        with tempfile.TemporaryDirectory() as d, patch.object(U, "USERS_DB_PATH", Path(d) / "users.db"):
            self.assertEqual(self.run_with([]), 1)  # chưa có dữ liệu
            U.init_users_db()
            self.assertEqual(self.run_with([], "matkhau-1", "matkhau-1"), 0)
            _, token, err = U.authenticate_user("admin", "matkhau-1")
            self.assertIsNone(err)
            self.assertEqual(self.run_with([], "matkhau-2", "go-nham"), 1)
            self.assertEqual(self.run_with([], "ngan"), 1)
            self.assertEqual(self.run_with(["khongco"]), 1)
            self.assertIsNotNone(U.get_user_by_token(token))  # các lần lỗi không đổi gì
            self.assertEqual(self.run_with(["ADMIN"], "matkhau-2", "matkhau-2"), 0)
            self.assertIsNone(U.get_user_by_token(token))  # máy cũ bị đăng xuất
            self.assertIsNotNone(U.authenticate_user("admin", "matkhau-1")[2])
            self.assertIsNone(U.authenticate_user("admin", "matkhau-2")[2])


if __name__ == "__main__":
    unittest.main()
