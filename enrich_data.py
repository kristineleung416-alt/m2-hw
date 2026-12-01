from pathlib import Path
import re, json

BASE = Path("/Users/kristine/Desktop/anth3323 m2 hw")
QMAP = {
    "上嶺皮村": "祖先的神位會安放在長子家中，其他弟弟常到長子家中拜祭。",
    "下嶺皮村": "大王爺是鎮守村的；村口的木箱有侯王神位，是政府人員設立。",
    "黃家圍": "村入口有一木箱，面向東涌道，內有一蚊香爐，插有殘香枝。",
    "石榴埔村": "石榴埔村上下兩村，各自設置大王爺及伯公神位，下村的羅豫章祠並不屬上村。",
    "莫家村": "莫家村的祭祖、炮會、侯王誕，甚至婚喪嫁娶等活動，村長樹玲都總管，負責分派各項工作。",
}
COL = {
    "上嶺皮村": 1, "下嶺皮村": 2, "黃家圍": 3, "石榴埔村": 4, "莫家村": 5,
}
STOP = set("""東涌 香港 居住 工作 不會 只是 很多 很少 本人 不知道 情況 地方 需要 多年
一家 一家 一家 子女 很多 出嫁 居民 村民 地方 日常 現在 以前""".split())

# 讀 ALL_weights
rows = []
for line in (BASE / "vosviewer/ALL_weights.txt").read_text(encoding="utf-8").splitlines()[1:]:
    p = line.split("\t")
    if len(p) >= 7:
        rows.append((p[0], [int(x) for x in p[1:7]]))

# 增強 data.js
s = (Path("data.js")).read_text(encoding="utf-8")
m = re.search(r"(const\s+DATA\s*=\s*)(\{.*?\})(\s*;)", s, re.S)
assert m, "DATA not found"
data = json.loads(m.group(2))

for v in data["villages"]:
    name = v["name"]
    ci = COL[name]
    freq = sorted(((w, c[ci]) for w, c in rows if c[ci] > 0 and w not in STOP),
                  key=lambda x: -x[1])[:10]
    v["keywords"] = [{"w": w, "n": n} for w, n in freq]
    v["quote"] = QMAP[name]

out = m.group(1) + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + m.group(3)
Path("data.js").write_text(out, encoding="utf-8")
print("data.js enriched")
for v in data["villages"]:
    print(v["name"], "->", "、".join(f"{k['w']}{k['n']}" for k in v["keywords"][:6]))
