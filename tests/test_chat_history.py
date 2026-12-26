import asyncio
import json
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from backend.services import bhld_service as S


class ChatHistoryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.file = Path(tmp.name) / "jobs.json"
        for p in (patch.object(S, "BHLD_JOBS_FILE", self.file), patch.dict(S._jobs, clear=True),
                  patch.object(S, "_start", lambda job, *a, **k: job.update(status="running")),
                  patch.object(S, "get_crm_status", return_value={})):
            p.start()
            self.addCleanup(p.stop)

    def finish(self, job, msg):
        job.update(status="done", result={"message": msg}, started_at=time.time(), thread_id="t")
        S._finish(job)

    def test_shared_by_account(self):
        a, b = {"id": 1, "full_name": "A"}, {"id": 2, "full_name": "B"}
        job = asyncio.run(S.create_job("báo giá\n- hs 623", {}, owner=a, attachments=["/u/0a1b2c3d_bang.xlsx"]))
        h = S.chat_history(a)
        self.assertEqual(h["sessions"][0]["items"][0]["job"]["status"], "running")  # máy kia thấy đang chạy
        self.finish(job, "Bảng")
        asyncio.run(S.reply_job(job, "Xuất excel"))
        self.finish(job, "Đã xuất")
        items = S.chat_history(a)["sessions"][0]["items"]
        self.assertEqual([(i["text"], i["job"]["result"]["message"]) for i in items],
                         [("báo giá\n- hs 623", "Bảng"), ("Xuất excel", "Đã xuất")])
        self.assertEqual(items[0]["files"], ["bang.xlsx"])
        self.assertEqual(S.chat_history(b)["sessions"], [])
        cur = S.chat_history(a)["cursor"]
        self.assertEqual(S.chat_history(a, cur)["sessions"], [])  # không đổi thì không gửi lại
        S.hide_job(job)
        h = S.chat_history(a, cur)
        self.assertEqual((h["sessions"], h["hidden"]), ([], [job["id"]]))
        self.assertTrue(json.loads(self.file.read_text())[0]["result"])  # dữ liệu vẫn còn

    def test_old_job_and_restart(self):
        old = dict(id="old", owner_id=1, request="câu đầu", created_at=1, updated_at=2, status="done", result={"message": "2"},
                   turns=[dict(status="need_info", result={"message": "1"}, at=1), dict(status="done", result={"message": "2"}, at=2)],
                   thread_id="t")
        S._jobs["old"] = old
        self.assertEqual([i["text"] for i in S.chat_history({"id": 1})["sessions"][0]["items"]], ["câu đầu", None])
        asyncio.run(S.reply_job(old, "câu ba"))
        S._save_jobs()
        S._jobs.clear()
        S._load_jobs()  # máy chủ khởi động lại khi đang chạy
        items = S.chat_history({"id": 1})["sessions"][0]["items"]
        self.assertEqual([i["text"] for i in items], ["câu đầu", None, "câu ba"])
        self.assertEqual(items[2]["job"]["status"], "error")

    def test_old_job_without_turns(self):
        S._jobs["o"] = dict(id="o", owner_id=1, request="câu đầu", created_at=1, status="done", result={"message": "kq"})
        it = S.chat_history({"id": 1})["sessions"][0]["items"]
        self.assertEqual([(i["text"], i["job"]["result"]["message"]) for i in it], [("câu đầu", "kq")])

    def test_separate_by_skill(self):
        """Skill dùng nhiều không đẩy mất lịch sử của skill khác hay người khác."""
        n = S.MAX_JOBS_KEPT + 5
        for i in range(n):
            S._jobs[f"a{i}"] = dict(id=f"a{i}", owner_id=1, skill_id=None if i % 2 else S.DEFAULT_SKILL_ID,
                                    request="x", created_at=10 + i, status="done")
        S._jobs["debt"] = dict(id="debt", owner_id=1, skill_id=S.DEBT, request="x", created_at=1, status="done")
        S._jobs["b"] = dict(id="b", owner_id=2, request="x", created_at=1, status="done")
        got = [(s["job_id"], s["skill_id"]) for s in S.chat_history({"id": 1})["sessions"]]
        self.assertIn(("debt", S.DEBT), got)
        self.assertEqual(sum(k == S.DEFAULT_SKILL_ID for _, k in got), S.HISTORY_SHOWN)
        S._save_jobs()
        ids = [j["id"] for j in json.loads(self.file.read_text())]
        self.assertTrue({"b", "debt"} <= set(ids))
        self.assertEqual(len(ids), S.MAX_JOBS_KEPT + 2)
        self.assertNotIn("a0", ids)


if __name__ == "__main__":
    unittest.main()
