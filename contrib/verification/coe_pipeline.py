# SPDX-License-Identifier: GPL-3.0-only
# Section 7 attribution terms in ATTRIBUTION.md.
import json, urllib.request, os

base = r"C:\Users\PC\Documents\deepseek-harness\default-workspace\poe2brain-verify"
loc_path = os.path.join(base, "coe_english.json")
if not os.path.exists(loc_path):
    url = "https://beta.craftofexile.com/json/poe2/1.0.1.1/localization/english.json?v=1798083935"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    data = urllib.request.urlopen(req, timeout=120).read().decode("utf-8")
    if data.lstrip().startswith(("coelang=", "extlang=", "uilang=")):
        data = data.split("=", 1)[1].rstrip().rstrip(";")
    with open(loc_path, "w", encoding="utf-8") as f:
        f.write(data)
    print("localization downloaded:", len(data), "bytes")

loc = json.load(open(loc_path, encoding="utf-8"))
print("loc type:", type(loc).__name__, "| keys:", list(loc.keys())[:10] if isinstance(loc, dict) else "?")
def L(i):
    if i is None:
        return "?"
    if isinstance(loc, dict):
        v = loc.get(str(i)) or loc.get(i)
        return str(v)[:60] if v is not None else f"<{i}>"
    if isinstance(loc, list):
        return str(loc[i])[:60] if i < len(loc) and loc[i] is not None else f"<{i}>"
    return f"<{i}>"

p = os.path.join(base, "coe_poe2_1.0.1.1_data.json")
raw = open(p, encoding="utf-8").read()[len("coedata="):].rstrip().rstrip(";")
d = json.loads(raw)
items = d["items"]["entries"]
classes = d["classes"]["entries"]
mods = d["mods"]["entries"]
modgroups = d["modgroups"]["entries"]
families = {f["id"]: f["key"] for f in d["families"]["entries"]}
classmods = d["classmods"]

# find Sekhema Sandals by label text
target = None
for it in items:
    if "Sekhema Sandals" in L(it["label"]):
        target = it
        break
print("item:", json.dumps(target)[:250])
cls_id = target["class"]
print("class id:", cls_id, "| class label:", L(classes[cls_id]["label"]) if cls_id < len(classes) else "?")
print("item drop level:", target["drop"])

# modgroup -> families; find MS modgroup ids
fam_ms = 73
cm = classmods.get(str(cls_id)) or classmods.get(cls_id)
print("classmods entry count:", len(cm) if cm else 0)

eligible = []
for mid, mult in cm.items():
    mod = next((m for m in mods if m["id"] == int(mid)), None)
    if mod is None:
        continue
    g = next((g for g in modgroups if g["id"] == mod["group"]), None)
    fams = (g or {}).get("families", [])
    if fam_ms in fams and mod["minlvl"] <= 82 and mod["maxlvl"] >= 82:
        eligible.append((mod, mult))

print("\nMS mods eligible at ilvl 82:")
for mod, mult in eligible:
    print(f"  mod {mod['id']} {L(mod['label'])} | minlvl {mod['minlvl']} maxlvl {mod['maxlvl']} | power {mod['power']} | mult {mult}")

# sum power over all eligible mods for the class at ilvl 82
total_power = 0.0
for mid, mult in cm.items():
    mod = next((m for m in mods if m["id"] == int(mid)), None)
    if mod is None:
        continue
    if mod["minlvl"] <= 82 and mod["maxlvl"] >= 82:
        total_power += float(mod["power"]) * float(mult)
print("\ntotal eligible power at ilvl 82:", round(total_power, 2))
for mod, mult in eligible:
    w = float(mod["power"]) * float(mult)
    print(f"  {L(mod['label'])}: weight {w} -> prob {w / total_power * 100:.4f}%")
