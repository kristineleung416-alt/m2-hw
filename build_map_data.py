# -*- coding: utf-8 -*-
"""整合四村 CSV + D04 Excel，產出互動地圖用的 data.js。"""
import csv, json, re
from pathlib import Path
from collections import Counter
from openpyxl import load_workbook

DL = Path("/Users/kristine/Downloads")
OUT = Path("/Users/kristine/Desktop/anth3323 m2 hw/qgis_map")


def rd(f):
    with open(DL / f, encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


persons = rd("persons_master.csv")
events = rd("events_long.csv")
villages = rd("villages.csv")

# ---- 事件種類字典（與 QGIS__.md 一致）----
EVT_DICT = {
    "宗教祭祀": ["侯王", "祭祖", "拜祭", "神位", "祠堂", "太公", "伯公", "大王爺", "上香",
                 "侯王誕", "觀音", "土地公", "天神", "木箱", "平安", "還神", "問杯", "聖杯", "圍門公"],
    "宗族制度": ["分家", "香燈錢", "祖業", "過繼", "過房", "招贅", "族譜", "祖屋", "太公",
                 "兄弟", "長子", "嫡", "房", "继承", "繼承"],
    "工作生計": ["工作", "海關", "水手", "餐館", "小輪", "印刷", "五金", "海員", "散工",
                 "種菜", "養雞", "耕田", "建築", "退休", "泥工", "鑿蠔", "酒樓", "地產經紀"],
    "遷移居住": ["遷", "搬", "香港", "美國", "廣州", "梅窩", "屯門", "沙田", "大角咀", "移居"],
    "婚姻家庭": ["結婚", "嫁", "妻子", "丈夫", "子女", "兒子", "女兒", "家庭", "屋企人", "家人", "結林"],
    "村落土地": ["土地", "田地", "地租", "收地", "賠償", "丁屋", "屋", "圍", "村長", "公所", "機關"],
    "地方傳說": ["傳說", "妖精", "神話", "風水"],
}


def classify(text):
    hits = [k for k, words in EVT_DICT.items() if any(w in text for w in words)]
    return hits or ["其他／不詳"]


# ---- 人名結構化 ----
def clean(v):
    return (v or "").strip()


people = []
for r in persons:
    text = " ".join(clean(r.get(k)) for k in
                    ["belief", "family", "work", "residence", "keywords", "event_types"])
    lat = float(r["lat_gcj02_approx"]) if clean(r.get("lat_gcj02_approx")) else None
    lng = float(r["lon_gcj02_approx"]) if clean(r.get("lon_gcj02_approx")) else None
    people.append({
        "id": clean(r["record_id"]),
        "village": clean(r["village"]),
        "name": clean(r["person"]),
        "age": clean(r["age"]),
        "house": clean(r["house_no"]),
        "residence": clean(r["residence"]),
        "family": clean(r["family"]),
        "work": clean(r["work"]),
        "belief": clean(r["belief"]),
        "keywords": clean(r["keywords"]),
        "events": classify(text),
        "page": clean(r["page"]),
        "interview": clean(r["interview"]),
        "source": clean(r["source_workbook"]),
        "lat": lat, "lng": lng,
        "conf": clean(r["coord_confidence"]),
    })

# ---- D04 黃家圍：從 Excel 加入 ----
wb = load_workbook(Path("/Users/kristine/Desktop/anth3323 m2 hw/T03D04_Text_Analysis.xlsx"), data_only=True)
ws = wb["人物資料"]
header = [clean(ws.cell(1, c).value) for c in range(1, ws.max_column + 1)]
cols = {h: i + 1 for i, h in enumerate(header) if h}

# 黃家圍近似座標（村落層級，與既有 villages.csv 同一精度）
HKW_LAT, HKW_LNG = 22.2890, 113.9430
CONF = "LOW-村落近似（黃家圍：東涌道一帶，村落層級）"

for r in range(2, ws.max_row + 1):
    pid = clean(ws.cell(r, cols.get("ID", 1)).value)
    if not pid:
        continue
    name = clean(ws.cell(r, cols.get("人名", 2)).value)
    # 只取主要人物（P），相關人物 R 略過，避免與其他村重複
    if not pid.startswith("P"):
        continue
    def cv(h):
        return clean(ws.cell(r, cols[h]).value) if h in cols else ""
    residence, family, work = cv("居住狀況"), cv("家庭及親屬"), cv("工作及日常工作") or cv("工作及日常生活")
    text = " ".join([name, residence, family, work])
    rid = "T03D04-" + pid
    people.append({
        "id": rid,
        "village": "黃家圍",
        "name": name,
        "age": cv("年齡"),
        "house": cv("住宅屋號"),
        "residence": residence,
        "family": family,
        "work": work,
        "belief": "侯王廟、拜祭、神位、祭祖（見 D04 高頻詞表）",
        "keywords": "神位；東涌；黃家圍；侯王廟；拜祭；分家；村長",
        "events": classify(text + " 侯王廟 拜祭 神位 祭祖 分家"),
        "page": "p1–25",
        "interview": "D04 OCR",
        "source": "T03D04_Text_Analysis.xlsx",
        "lat": HKW_LAT, "lng": HKW_LNG, "conf": CONF,
    })

# ---- 村落點（四村 + 黃家圍）----
vlist = [{
    "id": "HLP", "name": clean(v["village"]), "lat": float(v["lat_gcj02_approx"]),
    "lng": float(v["lon_gcj02_approx"]), "conf": clean(v["coord_confidence"]),
    "note": clean(v["note"]), "count": int(v["person_count"]),
} for v in villages]
for v in vlist:
    v["count"] = sum(1 for p in people if p["village"] == v["name"])
vlist.append({
    "id": "HKW", "name": "黃家圍", "lat": HKW_LAT, "lng": HKW_LNG,
    "conf": CONF, "note": "東涌道一帶；村落層級近似位置（由 D04 田野筆記補入）",
    "count": sum(1 for p in people if p["village"] == "黃家圍"),
})

# ---- 事件種類統計 ----
ev_counts = Counter()
for p in people:
    for e in p["events"]:
        ev_counts[e] += 1

# ---- 關鍵詞 tag cloud（由 keywords 欄统计）----
kw = Counter()
for p in people:
    for w in re.split(r"[；;、]", p["keywords"]):
        w = w.strip()
        if len(w) >= 2:
            kw[w] += 1

data = {
    "villages": vlist,
    "people": people,
    "eventCounts": dict(ev_counts),
    "keywordCounts": dict(kw.most_common(28)),
    "meta": {
        "title": "東涌村落鄉人誌",
        "note": "村落層級近似座標（LOW）；非住家座標。村內人物共享同一村落點。",
        "sources": "T0303 / T03D02 / T03D04 / T03D06 / T03D08 Text_Analysis.xlsx",
    },
}
js = "const DATA = " + json.dumps(data, ensure_ascii=False) + ";\n"
(OUT / "data.js").write_text(js, encoding="utf-8")

print("村:", len(vlist), "人:", len(people))
for v in vlist:
    print(f"  {v['name']:<8} {v['count']} 人  ({v['lat']},{v['lng']})")
print("事件:", dict(ev_counts))
print("data.js size:", (OUT / "data.js").stat().st_size, "bytes")
