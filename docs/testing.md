# 測試說明

## 本機執行

在專案根目錄執行（只用 Python 標準函式庫，不需要金鑰）：

```bash
python3 -m unittest discover -s tests -v
```

## 測試內容

| 檔案 | 檢查項目 |
|---|---|
| `tests/test_data.py` | `data.json` 的格式、必要欄位、數值範圍，以及資料整理函式 |
| `tests/test_map.py` | `map.json` 的格式、地圖與資料的縣市是否一致、縣市名稱正規化 |

`data.json` 的數值範圍：

| 欄位 | 允許範圍 |
|---|---|
| `rain_prob`（降雨機率） | 0–100 |
| `min_temp`、`max_temp`（氣溫） | -20–45，且最低溫不高於最高溫 |
| `aqi`（空氣品質指標） | 0–500 |

## 自動執行

- 開 PR 到 `main`，或對 PR 再次 push 時，GitHub Actions 會執行 `Tests / test`（`.github/workflows/test.yml`）。
- 定時更新與部署時也會先跑同一組測試，未通過就不部署。

## main 分支保護

合併到 `main` 需要同時符合：

1. 透過 PR 提出變更
2. 至少 1 位其他成員核准
3. `test` 檢查通過

管理員同樣受這些規則限制。
