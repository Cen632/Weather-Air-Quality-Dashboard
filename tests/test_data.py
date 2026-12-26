"""data.json 與資料整理函式的自動測試。

只使用標準函式庫、不需要任何金鑰，所以可以直接在 GitHub Actions 執行。
執行方式（專案根目錄）：
    python3 -m unittest discover -s tests -v
"""
import json
import sys
import unittest
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import fetch_data  # noqa: E402

REQUIRED_FIELDS = {
    "name": str,
    "rain_prob": int,
    "min_temp": int,
    "max_temp": int,
    "aqi": int,
}


class DataJsonTest(unittest.TestCase):
    """檢查 data.json：格式、必要欄位、數值範圍。"""

    @classmethod
    def setUpClass(cls):
        path = ROOT / "data.json"
        if not path.exists():
            raise unittest.SkipTest("找不到 data.json")
        with open(path, encoding="utf-8") as f:
            cls.data = json.load(f)  # 不是合法 JSON 會直接失敗

    # ---- 格式 ----
    def test_top_level_structure(self):
        self.assertIsInstance(self.data, dict)
        self.assertIn("updated_at", self.data)
        self.assertIn("counties", self.data)

    def test_updated_at_is_iso_time(self):
        datetime.fromisoformat(self.data["updated_at"])

    def test_counties_is_non_empty_list(self):
        self.assertIsInstance(self.data["counties"], list)
        self.assertGreater(len(self.data["counties"]), 0)

    # ---- 必要欄位 ----
    def test_required_fields_and_types(self):
        for county in self.data["counties"]:
            for field, ftype in REQUIRED_FIELDS.items():
                with self.subTest(county=county.get("name"), field=field):
                    self.assertIn(field, county)
                    # bool 也是 int 的子類別，要排除
                    self.assertIsInstance(county[field], ftype)
                    self.assertNotIsInstance(county[field], bool)

    def test_county_names_are_unique(self):
        names = [c["name"] for c in self.data["counties"]]
        self.assertEqual(len(names), len(set(names)))

    # ---- 數值範圍 ----
    def test_rain_probability_range(self):
        for c in self.data["counties"]:
            with self.subTest(county=c["name"]):
                self.assertTrue(0 <= c["rain_prob"] <= 100)

    def test_temperature_range(self):
        for c in self.data["counties"]:
            with self.subTest(county=c["name"]):
                self.assertTrue(-20 <= c["min_temp"] <= 45)
                self.assertTrue(-20 <= c["max_temp"] <= 45)

    def test_min_temp_not_above_max_temp(self):
        for c in self.data["counties"]:
            with self.subTest(county=c["name"]):
                self.assertLessEqual(c["min_temp"], c["max_temp"])

    def test_aqi_range(self):
        for c in self.data["counties"]:
            with self.subTest(county=c["name"]):
                self.assertTrue(0 <= c["aqi"] <= 500)


class ParseFunctionsTest(unittest.TestCase):
    """用假資料測試整理函式，不需要網路。"""

    def test_normalize_unifies_tai_character(self):
        self.assertEqual(fetch_data.normalize("台北市"), "臺北市")

    def test_parse_moenv_averages_and_skips_blank(self):
        rows = [
            {"county": "台北市", "aqi": "50"},
            {"county": "台北市", "aqi": "70"},
            {"county": "台北市", "aqi": ""},
        ]
        self.assertEqual(fetch_data.parse_moenv(rows), {"臺北市": 60})

    def test_parse_moenv_accepts_records_wrapper(self):
        rows = {"records": [{"county": "新北市", "aqi": "40"}]}
        self.assertEqual(fetch_data.parse_moenv(rows), {"新北市": 40})

    def test_build_data_keeps_only_common_counties(self):
        weather = {
            "臺北市": {"rain_prob": 30, "min_temp": 18, "max_temp": 24},
            "金門縣": {"rain_prob": 10, "min_temp": 15, "max_temp": 20},
        }
        data = fetch_data.build_data(weather, {"臺北市": 60, "新北市": 40})
        self.assertEqual([c["name"] for c in data["counties"]], ["臺北市"])


if __name__ == "__main__":
    unittest.main()
