# 地圖邊界資料來源

- 檔案：`twCounty2010merge.topo.json`
- 來源：[g0v/twgeojson](https://github.com/g0v/twgeojson)（`json/twCounty2010merge.topo.json`）
- 授權：該儲存庫 README 聲明為 CC0 1.0 Universal（作者放棄著作權）。儲存庫沒有獨立的 LICENSE 檔，底層行政區界圖資的原始來源未逐一核實，引用時請標註出處。
- 內容：22 個縣市（含金門、連江、澎湖），已簡化。
- 注意：名稱沿用 2010 年寫法（「台」、「桃園縣」），`scripts/build_map.py` 會轉成「臺」、「桃園市」以對應 `data.json`。

重新產生 `map.json`：

```
python3 scripts/build_map.py
```
