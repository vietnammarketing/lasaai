import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from backend.services import crm_session_service as C


class CrmAutoReloginTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        for p in (patch.object(C, "CRM_PROFILES_DIR", root / "profiles"), patch.object(C, "_KEY_FILE", root / "k"),
                  patch.dict(C.ENV, {"CRM_SECRET_KEY": ""})):
            p.start()
            self.addCleanup(p.stop)
        C._login_states.clear()

    def expire(self, uid=7):
        C._write_meta(uid, {"connected": True, "username": "sale", "crm_account": "a@b.c"})
        C.mark_crm_session_expired(uid)

    def test_encrypted_storage(self):
        C._save_credentials(7, "a@b.c", "Mật-khẩu!")
        raw = C._cred_file(7).read_text()
        self.assertNotIn("khẩu", raw)
        self.assertEqual(C._load_credentials(7), ("a@b.c", "Mật-khẩu!"))
        self.assertTrue(C.get_crm_status({"id": 7})["auto_relogin"])
        C.disconnect_crm({"id": 7})
        self.assertFalse(C.has_saved_credentials(7))

    def test_auto_relogin_success(self):
        self.expire()
        C._save_credentials(7, "a@b.c", "pw")

        def fake_login(user, u, p, auto=False):
            self.assertEqual((u, p, auto), ("a@b.c", "pw", True))
            C._write_meta(7, {"connected": True, "crm_account": u})
            return True
        with patch.object(C, "_run_headless_login", side_effect=fake_login) as login:
            self.assertTrue(C.ensure_crm_session(7))
            login.assert_called_once()
        self.assertTrue(C.get_crm_status({"id": 7})["connected"])

    def test_failure_stops_retrying(self):
        self.expire()
        C._save_credentials(7, "a@b.c", "pw")
        with patch.object(C, "_run_headless_login", return_value=False) as login:
            self.assertFalse(C.ensure_crm_session(7))
            self.assertFalse(C.ensure_crm_session(7))
            self.assertFalse(C.refresh_crm_session(7))
            login.assert_called_once()  # không thử lại, tránh gửi OTP liên tục
        meta = json.loads(C._meta_file(7).read_text())
        self.assertTrue(meta["auto_relogin_failed_at"])
        self.assertIn("Quản lý phiên CRM", C.get_crm_status({"id": 7})["message"])

    def test_no_saved_password(self):
        self.expire()
        with patch.object(C, "_run_headless_login") as login:
            self.assertFalse(C.ensure_crm_session(7))
            login.assert_not_called()


if __name__ == "__main__":
    unittest.main()
