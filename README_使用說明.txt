東涌村落鄉人誌 · 使用說明（ANTH3323 Module 2）
================================================

本資料夾依 QGIS__.md guideline 製作：先在 QGIS 建立專案，再輸出互動網頁。

【檔案】
- Week09_Villages.gpkg   QGIS GeoPackage，三個圖層：
    villages        5 個村落點（下嶺皮、上嶺皮、石榴埔、莫家、黃家圍）
    persons_master  34 位人物點（原有 27 + D04 黃家圍 6 位主要人物；村落不詳 1）
    events_long     113 列「人物 × 事件種類」
    CRS = EPSG:4326；座標為村落層級近似值（LOW），非住家座標。
- tungchung_fieldmap.qgz / .qgs   QGIS 專案：
    - 兩個 relation：persons_to_events、villages_to_persons
    - villages 圖層已設 HTML Map Tip（懸停顯示 Voyant Keywords / Collocates）
    - villages 圖層已設 Open URL Action「Open VOSviewer Network」，Action text = [% "vos_url" %]
    用 QGIS 開啟 .qgz 即可。若圖層路徑失效，重新指向本資料夾的 gpkg。
- 東涌村落鄉人誌.html   從上述資料輸出的互動網頁（騰訊地圖，合規底圖）
- data.js             網頁資料：由 build_web_data.py 從 gpkg 讀出（與 QGIS 同源），
                      再由 enrich_data.py 加入每村真實詞頻與原文 quote，
                      refine_data.py 修正村落座標，
                      write_stories.py 把 Excel 人物欄位改寫成通順的第三人稱故事（narrative）
- build_map_data.py / build_web_data.py / enrich_data.py / refine_data.py /
  write_stories.py / build_qgs.py  重新產生腳本
  （若只需更新人物故事，單獨執行 write_stories.py 即可；它會覆寫 data.js 的 narrative 欄位）

【互動網頁功能】
- 進站先顯示「關於這張地圖」彈窗，按「開始探索」才進入
- 上方三個分頁：地圖 / VOSviewer / 資料庫
- 地圖頁：
    - 村落以「放大版手繪村民圖示」標示（取代圓點），每村一個、顏色不同
    - 點村民：顯示村落檔案（村名、位置、人數、按頻率大小的關鍵詞、
      原文 quote、共現關係、詞語網絡連結）
    - 點關鍵詞：顯示提到該詞的人物紀錄
    - 左側三層瀏覽：① 點主題 → ② 選村 → ③ 人物清單（手繪頭像）→
      點人物 → 單筆紀錄（人物簡介段落、座標、Tagged with、來源頁碼）
- VOSviewer 頁：先顯示包裝過的封面說明，按「進入詞語網絡」才在新分頁
  開啟可滑動的 VOSviewer Online；右側列出從圖得出的六點結論
- 資料庫頁：主題勾選＋查看、熱門詞標籤（字越大＝提及越多，點詞看人物）、
  詞頻與共現表、按村瀏覽
- 地圖：拖曳平移、滾輪縮放；⌂ 主頁回主題清單；Esc 關彈窗
- 範圍限制在香港東涌（zoom 13–17）

【合規說明】
- 底圖：騰訊地圖 GL JS，金鑰由 WorkBuddy 代理，前端沒有放任何 key
- 座標：由公開地理資料查得村落點（WGS84）後轉為 GCJ-02；
  村落層級近似（LOW），沒有屋號或住家座標。五村都落在陸地上，
  已修正舊版近似值落在東涌灣水面的問題。
- 網頁必須在 http/https 或 WorkBuddy 預覽開啟；直接用 file:// 開啟時
  騰訊地圖 SDK 會拒絕，但其餘功能仍可使用

【資料來源】
T0303 / T03D02 / T03D04 / T03D06 / T03D08 Text_Analysis.xlsx
關鍵詞次數取自 vosviewer/ALL_weights.txt（五村合併Network的真是詞頻）
quote 取自五份村落田野筆記 TXT 原文

【對應 guideline 的提交項】
- Week09_Villages.gpkg（村落/人物/事件點與表）✓
- QGIS Project .qgz ✓
- Hover Map Tip（在 QGIS 把滑鼠放在村落點上）✓ 已設定
- Open VOSviewer Network Action ✓ 已設定
