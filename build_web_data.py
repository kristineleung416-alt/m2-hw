# -*- coding: utf-8 -*-
"""從 GeoPackage 讀出三個圖層，產生網頁用 data.js（與 QGIS 專案同源）。"""
import json, sqlite3, re
from pathlib import Path
from collections import Counter

BASE = Path("/Users/kristine/Desktop/anth3323 m2 hw/qgis_map")
GPKG = BASE / "Week09_Villages.gpkg"

con = sqlite3.connect(GPKG)
con.row_factory = sqlite3.Row

def rows(table):
    return [dict(r) for r in con.execute(f'SELECT * FROM "{table}"')]

# WKB 點解析（小端）
import struct
def wkb_point(blob):
    if blob is None:
        return None
    b = bytes(blob)
    # GeoPackage binary header: 2-byte magic "GP" + version + flags + 4-byte SRID
    if b[:2] == b"GP":
        flags = b[3]
        env_ind = (flags >> 1) & 0x07
        header_len = 8 + {0: 0, 1: 32, 2: 16, 3: 16, 4: 24}[env_ind]
        b = b[header_len:]
    iso = b[0]  # 0 = big endian, 1 = little endian
    endian = "<" if iso == 1 else ">"
    gtype = struct.unpack(endian + "I", b[1:5])[0]
    if gtype == 1:
        x, y = struct.unpack(endian + "dd", b[5:21])
        return (x, y)  # lon, lat
    return None

villages = []
for r in rows("villages"):
    xy = wkb_point(r["geom"])
    villages.append({
        "id": r["village"],
        "name": r["village"],
        "lng": xy[0] if xy else None,
        "lat": xy[1] if xy else None,
        "count": int(r["person_count"]) if str(r.get("person_count") or "").isdigit() else None,
        "conf": r.get("coord_confidence", ""),
        "note": r.get("note", ""),
        "top": r.get("top_terms", ""),
        "collocates": r.get("collocates", ""),
        "vos_url": r.get("vos_url", ""),
    })

def People(r):
    xy = wkb_point(r["geom"])
    return {
        "id": r["record_id"], "village": r["village"], "name": r["person"],
        "age": r.get("age", ""), "house": r.get("house_no", ""),
        "residence": r.get("residence", ""), "family": r.get("family", ""),
        "work": r.get("work", ""), "belief": r.get("belief", ""),
        "keywords": r.get("keywords", ""), "events": [e for e in str(r.get("event_types", "")).split("；") if e],
        "page": r.get("page", ""), "interview": r.get("interview", ""),
        "source": r.get("source_workbook", ""),
        "lng": xy[0] if xy else None, "lat": xy[1] if xy else None,
        "conf": r.get("coord_confidence", ""),
    }
people = [People(r) for r in rows("persons_master")]
for v in villages:
    v["count"] = sum(1 for p in people if p["village"] == v["name"])

event_counts = Counter()
for p in people:
    for e in p["events"]:
        event_counts[e] += 1
kw = Counter()
for p in people:
    for w in re.split(r"[；;、]", p["keywords"]):
        if len(w.strip()) >= 2:
            kw[w.strip()] += 1

data = {
    "villages": villages,
    "people": people,
    "eventCounts": dict(event_counts),
    "keywordCounts": dict(kw.most_common(30)),
    "meta": {
        "title": "東涌村落鄉人誌",
        "note": "村落層級近似座標（LOW-村落近似）；非住家座標。村內人物共享同一村落點。",
        "sources": "T0303 / T03D02 / T03D04 / T03D06 / T03D08 Text_Analysis.xlsx",
    },
}
(BASE / "data.js").write_text("const DATA = " + json.dumps(data, ensure_ascii=False) + ";\n", encoding="utf-8")
print("villages", len(villages), "people", len(people), "events", len(event_counts))
for v in villages:
    print(f"  {v['name']}: {v['count']}人 ({v['lat']},{v['lng']})")
print("data.js", (BASE / "data.js").stat().st_size, "bytes")
