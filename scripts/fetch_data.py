"""抓取氣象署（降雨機率、氣溫）與環境部（AQI）資料，輸出 data.json。

金鑰只從環境變數讀取，不寫在程式碼裡：
    CWA_API_KEY    中央氣象署開放資料平臺授權碼
    MOENV_API_KEY  環境部環境資料開放平臺 API Key

用法：
    python3 scripts/fetch_data.py            # 輸出到 data.json
    python3 scripts/fetch_data.py out.json   # 指定輸出檔
"""
import json
import os
import statistics
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

CWA_URL = "https://opendata.cwa.gov.tw/api/v1/rest/datastore/F-C0032-001"
MOENV_URL = "https://data.moenv.gov.tw/api/v2/aqx_p_432"
TZ_TW = timezone(timedelta(hours=8))


def normalize(name):
    """「台北市」與「臺北市」寫法不一，統一成「臺」才能對應。"""
    return name.replace("台", "臺").strip()


def http_get_json(url, params):
    """發出請求並回傳 JSON。錯誤訊息不含網址，避免金鑰出現在 log。"""
    full = url + "?" + urllib.parse.urlencode(params)
    try:
        # 環境部的 Cloudflare 會擋 Python 預設的 User-Agent（403 / 1010），需自行指定
        req = urllib.request.Request(full, headers={"User-Agent": "weather-dashboard/1.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code} 來自 {url}") from None
    except urllib.error.URLError as e:
        raise RuntimeError(f"連線失敗 {url}：{e.reason}") from None


def parse_cwa(payload):
    """整理 F-C0032-001：每縣市取「最近一個時段」的降雨機率與氣溫。

    回傳 {縣市: {"rain_prob": int, "min_temp": int, "max_temp": int}}
    """
    result = {}
    for loc in payload["records"]["location"]:
        elements = {e["elementName"]: e for e in loc["weatherElement"]}
        first = lambda key: int(elements[key]["time"][0]["parameter"]["parameterName"])
        result[normalize(loc["locationName"])] = {
            "rain_prob": first("PoP"),
            "min_temp": first("MinT"),
            "max_temp": first("MaxT"),
        }
    return result


def parse_moenv(payload):
    """整理 aqx_p_432：同一縣市有多個測站，取 AQI 平均（略過空值）。

    回傳 {縣市: aqi}
    """
    by_county = {}
    # 環境部有時直接回傳清單，有時包在 {"records": [...]} 裡，兩種都接受
    records = payload if isinstance(payload, list) else payload["records"]
    for rec in records:
        aqi = str(rec.get("aqi", "")).strip()
        if not aqi.lstrip("-").isdigit():
            continue
        by_county.setdefault(normalize(rec["county"]), []).append(int(aqi))
    return {c: round(statistics.mean(v)) for c, v in by_county.items() if v}


def build_data(weather, aqi, now=None):
    """合併兩邊資料，只保留兩邊都有的縣市。"""
    now = now or datetime.now(TZ_TW)
    counties = [
        {"name": name, **weather[name], "aqi": aqi[name]}
        for name in sorted(set(weather) & set(aqi))
    ]
    return {"updated_at": now.isoformat(timespec="seconds"), "counties": counties}


def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else "data.json"
    keys = {k: os.environ.get(k) for k in ("CWA_API_KEY", "MOENV_API_KEY")}
    missing = [k for k, v in keys.items() if not v]
    if missing:
        sys.exit(f"缺少環境變數：{', '.join(missing)}")

    cwa = http_get_json(
        CWA_URL, {"Authorization": keys["CWA_API_KEY"], "format": "JSON"}
    )
    moenv = http_get_json(
        MOENV_URL,
        {"api_key": keys["MOENV_API_KEY"], "format": "json", "limit": 1000},
    )

    data = build_data(parse_cwa(cwa), parse_moenv(moenv))
    if not data["counties"]:
        sys.exit("沒有任何縣市資料，請檢查 API 回傳格式")

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"已輸出 {out_path}：{len(data['counties'])} 個縣市")


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, KeyError, ValueError, TypeError) as e:
        sys.exit(f"失敗：{type(e).__name__}: {e}")
