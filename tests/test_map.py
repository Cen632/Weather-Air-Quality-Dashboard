"""map.json（地圖路徑）的自動測試：格式，以及與 data.json 的縣市是否對得上。"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build_map  # noqa: E402


class MapJsonTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(ROOT / "map.json", encoding="utf-8") as f:
            cls.map = json.load(f)
        with open(ROOT / "data.json", encoding="utf-8") as f:
            cls.data = json.load(f)

    def test_view_box_is_valid(self):
        vb = self.map["viewBox"]
        self.assertEqual(len(vb), 4)
        self.assertEqual(vb[:2], [0, 0])
        self.assertTrue(vb[2] > 0 and vb[3] > 0)

    def test_every_feature_has_name_and_path(self):
        for f in self.map["features"]:
            with self.subTest(name=f.get("name")):
                self.assertTrue(f["name"])
                self.assertTrue(f["d"].startswith("M"))

    def test_feature_names_are_unique(self):
        names = [f["name"] for f in self.map["features"]]
        self.assertEqual(len(names), len(set(names)))

    def test_map_and_data_counties_match(self):
        """地圖少一塊或名稱對不上，網站就會出現沒有顏色的縣市。"""
        map_names = {f["name"] for f in self.map["features"]}
        data_names = {c["name"] for c in self.data["counties"]}
        self.assertEqual(map_names - data_names, set(), "地圖有、資料沒有")
        self.assertEqual(data_names - map_names, set(), "資料有、地圖沒有")


class BuildMapHelpersTest(unittest.TestCase):
    def test_normalize_names(self):
        self.assertEqual(build_map.normalize("台北市"), "臺北市")
        self.assertEqual(build_map.normalize("桃園縣"), "桃園市")
        self.assertEqual(build_map.normalize("宜蘭縣"), "宜蘭縣")


if __name__ == "__main__":
    unittest.main()
