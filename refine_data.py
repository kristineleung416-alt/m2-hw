from pathlib import Path
import re, json

BASE = Path("/Users/kristine/Desktop/anth3323 m2 hw")
# 東涌河谷陸地上的村落層級近似位置（取代舊落在東涌灣水面的座標）
# 仍標註 LOW：不是住家座標，只是讓村民圖示站在陸地上
VILLAGE_COORD = {
    "下嶺皮村": (22.2910, 113.9400),
    "上嶺皮村": (22.2935, 113.9390),
    "石榴埔村": (22.2970, 113.9410),
    "莫家村":   (22.2945, 113.9445),
    "黃家圍":   (22.2900, 113.9415),
}

def clean(v):
    return re.sub(r"\s+", " ", str(v or "")).strip()

def narrative(p):
    """把人物欄位串成段落，而非關鍵詞列"""
    name = clean(p.get("name")) or "受訪者"
    age = clean(p.get("age"))
    vil = clean(p.get("village")) or "村"
    parts = [f"{name}" + (f"（{age}歲）" if age else "") + f"居於{vil}。"]
    if p.get("residence"):
        parts.append(f"居住情況：{clean(p['residence'])}。")
    if p.get("family"):
        parts.append(f"家庭方面，{clean(p['family'])}。")
    if p.get("work"):
        parts.append(f"工作方面，{clean(p['work'])}。")
    if p.get("belief"):
        parts.append(f"信仰與祭祀方面，{clean(p['belief'])}。")
    return "".join(parts)

s = Path("data.js").read_text(encoding="utf-8")
m = re.search(r"(const\s+DATA\s*=\s*)(\{.*?\})(\s*;)", s, re.S)
assert m
data = json.loads(m.group(2))

for v in data["villages"]:
    if v["name"] in VILLAGE_COORD:
        lat, lng = VILLAGE_COORD[v["name"]]
        v["lat"], v["lng"] = lat, lng
        v["conf"] = "LOW-村落近似（陸地）"

for p in data["people"]:
    if p.get("village") in VILLAGE_COORD:
        lat, lng = VILLAGE_COORD[p["village"]]
        p["lat"], p["lng"] = lat, lng
        p["conf"] = "LOW-村落近似（陸地）"
    p["narrative"] = narrative(p)

out = m.group(1) + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + m.group(3)
Path("data.js").write_text(out, encoding="utf-8")
print("refined: coords + narrative")
for v in data["villages"]:
    print(v["name"], v["lat"], v["lng"])
print("\nsample narrative:")
print(data["people"][0]["narrative"])
