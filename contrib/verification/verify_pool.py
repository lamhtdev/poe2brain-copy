# SPDX-License-Identifier: GPL-3.0-only
# Section 7 attribution terms in ATTRIBUTION.md.
import sqlite3

db = r"C:\Users\PC\Documents\deepseek-harness\default-workspace\.poe2brain\venv\Lib\site-packages\poe2brain\_data\poe2.sqlite"
con = sqlite3.connect(db)
cur = con.cursor()

print("=== POOL RECOMPUTATION: Boots_int, pool='normal', required_level <= 82 ===")
rows = list(cur.execute(
    "SELECT affix_side, COUNT(*), SUM(weight) FROM mod_tiers "
    "WHERE base_group_slug='Boots_int' AND source_pool='normal' AND required_level <= 82 "
    "GROUP BY affix_side"))
total = 0
for side, cnt, w in rows:
    print(f"  {side}: {cnt} mods, weight {w}")
    total += w
print("  TOTAL eligible weight:", total)
t1 = cur.execute(
    "SELECT weight FROM mod_tiers WHERE base_group_slug='Boots_int' AND source_pool='normal' "
    "AND mod_type='MovementVelocity' AND display_tier=1").fetchone()[0]
print("  T1 35% MS weight:", t1)
print("  DB-computed hit probability: %.6f  (1 in %.1f)" % (t1 / total, total / t1))
print("  Tool claimed: 0.009005 (1 in 111.05)")
print("  MATCH" if abs(t1 / total - 0.009005) < 1e-6 else "  MISMATCH")

print("\n=== CONFIDENCE BREAKDOWN OF THE POOL (weight_confidence) ===")
for conf, cnt, w in cur.execute(
    "SELECT weight_confidence, COUNT(*), SUM(weight) FROM mod_tiers "
    "WHERE base_group_slug='Boots_int' AND source_pool='normal' AND required_level <= 82 "
    "GROUP BY weight_confidence"):
    print(f"  {conf}: {cnt} mods, weight {w} ({100.0 * w / total:.1f}%)")
