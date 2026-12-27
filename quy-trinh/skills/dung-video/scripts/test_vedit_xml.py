"""Test timeline .xml cho Premiere. Chay: python -m unittest test_vedit_xml -v (trong folder scripts)"""
import subprocess, sys, tempfile, unittest
from pathlib import Path
from urllib.parse import unquote
from xml.etree import ElementTree as ET

VEDIT = Path(__file__).with_name("vedit.py")

class XmlPremiere(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        goc = Path(cls.tmp.name).resolve() / "du an"
        (goc / "Video raw").mkdir(parents=True)
        cls.clip = goc / "Video raw" / "canh 01.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=1280x720:r=30:d=2", "-f", "lavfi", "-i", "sine=d=2",
                        "-pix_fmt", "yuv420p", "-shortest", str(cls.clip)], check=True)
        cam = goc / "Video raw" / "cam.mov"  # file khong co tieng
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=1280x720:r=30:d=2", "-pix_fmt", "yuv420p", str(cam)], check=True)
        (goc / "plan.csv").write_text("track,file,in,out,start,fade,lut,gain,note\nV1+A1,Video raw/canh 01.mp4,0,1,,,,,\nV1,Video raw/cam.mov,0,1,,,,,\n", encoding="utf-8")
        subprocess.run([sys.executable, str(VEDIT), "build", str(goc / "plan.csv"), str(goc / "t.xml"), "--fps", "30", "--name", "t"], check=True, capture_output=True)
        cls.xml = ET.parse(goc / "t.xml")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_duong_dan_o_dia_kieu_premiere(self):
        u = self.xml.find(".//pathurl").text
        self.assertRegex(u, r"^file://localhost/[A-Za-z]%3a/")
        self.assertEqual(Path(unquote(u[len("file://localhost/"):])), self.clip)

    def test_ten_file_khong_bi_ma_hoa(self):
        self.assertEqual(self.xml.find(".//file/name").text, "canh 01.mp4")

    def test_chi_khai_tieng_khi_file_co_tieng(self):
        co = {f.findtext("name"): f.find("media/audio") is not None for f in self.xml.iter("file") if f.find("name") is not None}
        self.assertEqual(co, {"canh 01.mp4": True, "cam.mov": False})

    def test_sequence_co_khung_hinh_theo_clip_dau(self):
        c = self.xml.find(".//sequence/media/video/format/samplecharacteristics")
        self.assertIsNotNone(c)
        self.assertEqual((c.findtext("width"), c.findtext("height"), c.findtext("rate/timebase")), ("1280", "720", "30"))

if __name__ == "__main__":
    unittest.main()
