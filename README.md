# 東涌村落鄉人誌

ANTH3323 Module 2 · Digital Humanities 功課成果

以五份田野筆記（D02 上嶺皮、D03 下嶺皮、D04 黃家圍、D06 石榴埔、D08 莫家村）為材料，結合 Voyant 文字分析、VOSviewer 詞語共現網絡與 QGIS 地理位置，製作的互動鄉人誌。

## 開啟網頁

- `index.html`：直接開啟（或經 GitHub Pages 根網址）
- 網頁含三個分頁：地圖、VOSviewer、資料庫
- `data.js`：網頁資料，含村落、人物、故事與詞頻

> 注意：底圖使用騰訊地圖 SDK，其密鑰由 WorkBuddy 預覽環境注入。
> 在 GitHub Pages 或其他靜態空間開啟時，底圖與村民標記不會顯示，
> 但三分頁、人物故事、主題瀏覽、VOSviewer 與資料庫功能仍可正常使用。

## 檔案說明

| 檔案 | 用途 |
|---|---|
| `Week09_Villages.gpkg` | QGIS GeoPackage，含 villages / persons_master / events_long 三層 |
| `tungchung_fieldmap.qgz` / `.qgs` | QGIS 專案，含 Map Tip 與 Open URL Action |
| `*.csv` | 村落、人物、事件原始資料 |
| `*.py` | 資料產生腳本（build / enrich / refine / write_stories） |
| `README_使用說明.txt` | 詳細使用說明 |

## 資料與隱私

人物故事改寫自田野筆記與 Text Analysis Excel 的真實欄位，沒有加入虛構情節。
資料涉及受訪者的姓名、年齡、家庭與宗教觀點，僅供課堂作業用途，請勿轉載或另作使用。
