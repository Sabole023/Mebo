"""Đọc và ghi cùng một file cùng lúc không được báo lỗi."""
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

from mebo import tep


class Tep(unittest.TestCase):
    def test_doc_luc_dang_ghi(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "a.json"
            tep.ghi_json(p, {"so": 0})
            loi, xong = [], threading.Event()

            def doc():
                while not xong.is_set():
                    try:
                        tep.doc_json(p, None)["so"]
                    except Exception as e:
                        loi.append(repr(e))

            luong = threading.Thread(target=doc)
            luong.start()
            for i in range(150):
                tep.ghi_json(p, {"so": i})
            xong.set()
            luong.join()
            self.assertEqual(loi, [])

    def test_bi_tu_choi_thoang_qua_thi_thu_lai_con_mai_thi_bao(self):
        with mock.patch.object(Path, "read_text", side_effect=[PermissionError(), PermissionError(), '{"a": 1}']):
            self.assertEqual(tep.doc_json("x", None), {"a": 1})
        with mock.patch.object(Path, "read_text", side_effect=PermissionError()), mock.patch.object(tep.time, "sleep"):
            self.assertRaises(PermissionError, tep.doc_json, "x", None)


if __name__ == "__main__":
    unittest.main()
