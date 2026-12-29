# SPDX-License-Identifier: GPL-3.0-only
# Section 7 attribution terms in ATTRIBUTION.md.
import json

base = r"C:\Users\PC\Documents\deepseek-harness\default-workspace\poe2brain-verify"
loc = json.load(open(base + r"\coe_english.json", encoding="utf-8"))
def L(i):
    if i is None: return "?"
    return str(loc[i])[:40] if i < len(loc) and loc[i] is not None else f"<{i}>"

raw = open(base + r"\coe_poe2_1.0.1.1_data.json", encoding="utf-8").read()[len("coedata="):].rstrip().rstrip(";")
d = json.loads(raw)
mods = {m["id"]: m for m in d["mods"]["entries"]}
groups = {g["id"]: g for g in d["modgroups"]["entries"]}
fam = {f["id"]: f["key"] for f in d["families"]["entries"]}
cm = d["classmods"].get("11")

print("=== modgroup details for MS-family mods in class 11 ===")
for mid, mult in cm.items():
    m = mods.get(int(mid))
    if not m: continue
    g = groups.get(m["group"])
    if 73 in (g or {}).get("families", []):
        print(f"mod {mid} {L(m['label'])} | group {m['group']} | gtags {g['gtags']} adds {g['adds']} "
              f"influence {g['influence']} domain {g['domain']} type {g['type']} | mult {mult}")

print("\n=== how many class-11 modgroups have gtags/adds/influence != 0 (non-plain) ===")
from collections import Counter
flags = Counter()
plain = 0
for mid, mult in cm.items():
    m = mods.get(int(mid))
    if not m: continue
    g = groups.get(m["group"])
    if g["gtags"] or g["adds"] or g.get("influence"):
        flags["gated"] += 1
    else:
        plain += 1
print("gated groups:", flags["gated"], "| plain groups:", plain)

# recompute: only normal-roll mods (influence == 6), minlvl<=82
total = 0.0
t1_w = 0.0
included = 0
for mid, mult in cm.items():
    m = mods.get(int(mid))
    if not m: continue
    g = groups.get(m["group"])
    if g.get("influence") != 6:
        continue
    if m["minlvl"] <= 82 and m["maxlvl"] >= 82:
        w = float(m["power"]) * float(mult)
        total += w
        included += 1
        if 73 in g.get("families", []):
            print(f"  normal MS mod {L(m['label'])}: power {m['power']} mult {mult} -> {w}")
            if m["minlvl"] == 82:
                t1_w = w
print("\nincluded normal mods:", included)
print("plain pool total:", round(total, 2))
print("35% MS probability (CoE, normal pool):", f"{t1_w / total * 100:.4f}%")
print("our DB: 0.9005%")
