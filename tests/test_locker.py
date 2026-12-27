"""Use a temporary SQLite database to exercise the sharing lifecycle."""
import unittest
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from fastapi import HTTPException

from backend import locker


class LockerTests(unittest.TestCase):
    def test_private_publish_edit_revoke_and_replace(self):
        with TemporaryDirectory() as temp, patch.object(locker, "DB", Path(temp) / "test.sqlite3"):
            with contextmanager(locker.database)() as db:
                record = locker.Record(address="alice", summary={"name": "A"}, notes="Private")
                self.assertIsNone(locker.save_locker(record, "alice", db)["code"])
                self.assertEqual(locker.read_locker("bob", db)["notes"], "")
                with self.assertRaises(HTTPException) as error:
                    locker.save_locker(record, "bob", db)
                self.assertEqual(error.exception.status_code, 409)
                record.publish = True
                link = locker.CardLink(code=locker.save_locker(record, "alice", db)["code"])

            with contextmanager(locker.database)() as db:
                record.summary.name = "Updated"
                self.assertEqual(locker.save_locker(record, "alice", db)["code"], link.code)
                shared = locker.emergency(link, db)
                self.assertEqual(shared.name, "Updated")
                self.assertNotIn("notes", shared.model_dump())
                self.assertNotIn("address", shared.model_dump())
                record.publish = False
                locker.save_locker(record, "alice", db)
                with self.assertRaises(HTTPException) as error:
                    locker.emergency(link, db)
                self.assertEqual(error.exception.status_code, 404)
                record.publish = True
                self.assertNotEqual(locker.save_locker(record, "alice", db)["code"], link.code)
