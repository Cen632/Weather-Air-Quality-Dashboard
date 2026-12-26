"""把縣市邊界 TopoJSON 轉成網站可直接使用的 SVG 路徑（map.json）。

只用標準函式庫。用法（專案根目錄）：
    python3 scripts/build_map.py

資料來源：g0v/twgeojson 的 twCounty2010merge.topo.json（CC0 1.0），
放在 scripts/source/，說明見該資料夾的 README.md。

這支腳本只在「更換邊界資料」時才需要執行；網站執行時只讀取產生好的 map.json。
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "scripts" / "source" / "twCounty2010merge.topo.json"
OUTPUT = ROOT / "map.json"
SCALE = 100  # 1 度經度 ≈ 100 個 SVG 單位（只影響 viewBox 大小，不影響外觀）


def normalize(name):
    """與 fetch_data.py 一致：「台」→「臺」；舊資料的「桃園縣」已改制為「桃園市」。"""
    name = name.replace("台", "臺").strip()
    return {"桃園縣": "桃園市"}.get(name, name)


def decode_arcs(topo):
    """TopoJSON 的弧線是量化後的差量座標，要累加再乘上縮放，還原成經緯度。"""
    sx, sy = topo["transform"]["scale"]
    tx, ty = topo["transform"]["translate"]
    arcs = []
    for arc in topo["arcs"]:
        x = y = 0
        points = []
        for dx, dy in arc:
            x += dx
            y += dy
            points.append((x * sx + tx, y * sy + ty))
        arcs.append(points)
    return arcs


def ring_points(ring, arcs):
    """把一圈由多條弧線組成的環接起來。負數索引表示該弧線要反向。"""
    points = []
    for index in ring:
        arc = arcs[index] if index >= 0 else arcs[~index][::-1]
        points.extend(arc if not points else arc[1:])  # 銜接點只留一個
    return points


def polygons_of(geometry):
    """統一成「多邊形清單」：Polygon 視為只有一個的 MultiPolygon。"""
    if geometry["type"] == "Polygon":
        return [geometry["arcs"]]
    if geometry["type"] == "MultiPolygon":
        return geometry["arcs"]
    raise ValueError("不支援的幾何類型：" + geometry["type"])


def main():
    topo = json.loads(SOURCE.read_text(encoding="utf-8"))
    arcs = decode_arcs(topo)
    geometries = next(iter(topo["objects"].values()))["geometries"]

    # 以所有點的範圍決定投影與 viewBox
    all_points = [
        p
        for g in geometries
        for polygon in polygons_of(g)
        for ring in polygon
        for p in ring_points(ring, arcs)
    ]
    lon0 = min(p[0] for p in all_points)
    lon1 = max(p[0] for p in all_points)
    lat0 = min(p[1] for p in all_points)
    lat1 = max(p[1] for p in all_points)
    # 等距圓柱投影：經度要乘上 cos(緯度)，否則東西向會被拉寬
    k = math.cos(math.radians((lat0 + lat1) / 2))
    pad = 2

    def project(lon, lat):
        return ((lon - lon0) * k * SCALE + pad, (lat1 - lat) * SCALE + pad)

    features = []
    for g in geometries:
        parts = []
        for polygon in polygons_of(g):
            for ring in polygon:
                pts = [project(*p) for p in ring_points(ring, arcs)]
                parts.append(
                    "M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z"
                )
        features.append({"name": normalize(g["properties"]["name"]), "d": "".join(parts)})

    features.sort(key=lambda f: f["name"])
    width = (lon1 - lon0) * k * SCALE + pad * 2
    height = (lat1 - lat0) * SCALE + pad * 2
    out = {
        "source": "g0v/twgeojson twCounty2010merge (CC0 1.0)",
        "viewBox": [0, 0, round(width, 1), round(height, 1)],
        "features": features,
    }
    OUTPUT.write_text(
        json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )
    print(f"已輸出 {OUTPUT.name}：{len(features)} 個縣市，{OUTPUT.stat().st_size / 1024:.1f} KB")


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, ValueError) as e:
        sys.exit(f"失敗：{type(e).__name__}: {e}")
