# Dual-Source Craft Odds Verification (contrib/verification)

Independent cross-check pipeline that compares poe2brain's datamined craft odds
against Craft of Exile's compiled data, so recommendations never rely on a
single source. Built 2026-12-29 after the Runic Fork incident.

## The two sources

| Source | Data | Patch (as of build date) | Weights |
|---|---|---|---|
| A: poe2brain DB | `.poe2brain` SQLite `poe2.sqlite` (`mod_tiers`, `base_items`, `meta`) | client 1.0.0.5 | datamined `dat_direct` / community `measured` |
| B: Craft of Exile | `https://beta.craftofexile.com/json/poe2/<patch>/data.json` (a `coedata={...};` JS wrapper) + `localization/english.json` | 1.0.1.1 | extrapolated `power` scheme (their Weightings page) |

## Scripts

- `verify_pool.py` — recompute Source A odds straight from the SQLite weights.
  Example: 35% MS on Sekhema Sandals @ ilvl 82 = 1000 / 111,050 = 0.9005%.
- `fetch_data_json.py` — download CoE `data.json` for the latest patch
  (fix the patch number in the URL when CoE updates; watch their changelog).
- `coe_pipeline.py` — downloads the english localization if missing, then runs the
  full Source B extraction: base -> class -> classmods -> modgroups -> families ->
  probability per mod.
- `coe_recompute.py` — same, restricted to the normal roll pool
  (`modgroup.influence == 6`); rune-gated mods (influence=1002, e.g. Uhtred's)
  are excluded, matching a plain transmute.
- `craftofexile_checklist.md` — reference spot-check table with recorded verdicts.

Note: paths inside the scripts point at a local `.poe2brain` venv and workspace
folders (Windows build machine); adjust for your setup.

## Known result

35% Movement Speed, Boots (INT), ilvl 82:
- Source A: **0.9005%** (uniform 1000/tier)
- Source B: **0.6973%** (value-scaled 35,000)
- Verdict: quote as a range (0.7%–0.9%); disagreement is methodology, not patch drift.
  Tie-breaker = in-game empirical mass-craft data (not yet collected).

## Usage

```bash
# one-time: fetch CoE data for the current patch
python fetch_data_json.py
python fetch_loc.py
# cross-check a mod (edit the base/class/target inside coe_pipeline.py)
python coe_pipeline.py
python coe_recompute.py
```
