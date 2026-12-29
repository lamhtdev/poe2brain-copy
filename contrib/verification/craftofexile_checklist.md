# Craft of Exile Cross-Check Checklist (generated 2026-12-29)

Source A (our local DB): poe2brain poe2.sqlite — client 1.0.0.5, weights labeled measured/dat_direct.
Source B (check against): https://beta.craftofexile.com/?game=poe2 — patch 1.0.1.1.
Where to look on B: open Calculator → pick base → "Mod pool" table, or Data → Modifier Viewer (filter by item class).

## Spot-checks (all `normal` mod pool)

| # | Item class | Mod | Tier | Req lvl | Our weight | Check |
|---|---|---|---|---|---|---|
| 1 | Boots (Sekhema Sandals) | 35% increased Movement Speed | T1 | 82 | **1000** | |
| 2 | Boots | 30% MS | T2 | 65 | 1000 | |
| 3 | Boots | 25% MS | T3 | 46 | 1000 | |
| 4 | Boots | 20% MS | T4 | 33 | 1000 | |
| 5 | Boots (int: Sekhema) | Chaos Res T1 | T1 | 81 | **250** | |
| 6 | Boots (int) | Chaos Res T2 | T2 | 68 | **1000** | |
| 7 | Boots (int) | Chaos Res T3 | T3 | 56 | 1000 | |
| 8 | Boots (int) | Chaos Res T4 | T4 | 44 | **250** | |
| 9 | Boots | Fire Res T2 | T2 | 71 | 1000 | |
| 10 | Boots | Cold Res T2 | T2 | 71 | 1000 | |
| 11 | Boots | Lightning Res T2 | T2 | 71 | 1000 | |
| 12 | Sekhema Sandals ilvl 82 | FULL transmute pool | — | — | **111,050** (44 pre / 81 suf) | |

Rows 1–4: every MS tier carries weight 1000 → T1 hit = 1000/111050 ≈ 0.9% per Transmute.
Rows 5–8: non-uniform chaos-res weighting on int boots — the strongest staleness test.

## How to fill it
On beta.craftofexile.com: Calculator → select base "Sekhema Sandals" (or any boots) → open Mod Pool → find "Movement Speed" / "Chaos Resistance" → note the weight value shown per tier. Write the value in the Check column; mismatches = our DB stale on that mod (or their data differs).

## AUTOMATED CROSS-CHECK RESULT (2026-12-29, extraction from beta.craftofexile.com json/poe2/1.0.1.1/data.json)
Pipeline: poe2brain-verify/coe_pipeline.py + coe_recompute.py. No browser needed — CoE data is plain JS-assignment JSON.

| # | Mod | Our DB | CoE 1.0.1.1 | Verdict |
|---|---|---|---|---|
| 1 | 35% MS T1 (82) | 1000 | 35,000 (power 35 × 1000) | ⚠️ different scheme |
| 2 | 30% MS T2 (65) | 1000 | 30,000 | ⚠️ different scheme |
| 3 | 25% MS T3 (46) | 1000 | 25,000 | ⚠️ different scheme |
| 4 | 20% MS T4 (33) | 1000 | 20,000 | ⚠️ different scheme |
| 12 | pool @ ilvl 82 | 111,050 (125 mods) | 5,019,133.5 (135 mods) | ⚠️ scale differs |
| — | **35% MS probability** | **0.9005%** | **0.6973%** | **~29% disagreement** |

### Why they differ (root causes, both real)
1. CoE scales MS weights by mod value (10/15/20/25/30/35 ×1000) — their documented "extrapolated" power scheme.
   Our DB has uniform 1000/tier from TWO independent sources (dat_direct from GGG client 1.0.0.5 dat64 + community measured).
2. CoE's normal pool has 135 mods vs our 125 — incl. a few we lack (e.g., mod 2465) → their pool larger → lower odds.
3. NOT patch drift: CoE changelog shows no MS weight changes between 1.0.0.5 and 1.0.1.1.
4. Rune-gated mods (Uhtred's, influence=1002) correctly excluded from both normal pools.

### Verdict
- Both tools' data is internally consistent; they disagree ~29% on MS odds due to weighting methodology.
- Our uniform-1000 MS weights have stronger provenance (dat64 + measured agreement); CoE's are extrapolated.
- Tie-breaker still missing: in-game empirical mass-craft data. Until then, treat craft odds as a RANGE (0.7%–0.9% for this case).
- CoE is genuinely more up-to-date patch-wise (1.0.1.1 vs our 1.0.0.5) — worth using as the freshness reference.
