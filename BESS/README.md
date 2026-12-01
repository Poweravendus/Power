# India BESS database and model

`India_BESS_Database_Model.xlsx` – sheets: Projects (awards), Splits (6 tables), Operational (commissioned, open sources), Model (player-wise MW/MWh to FY32E), CEA_Status, Notes.

Rebuild:
```
python3 -I tools/build_bess.py data/projects_base.json India_BESS_Database_Model.xlsx
python3 <xlsx skill>/scripts/recalc.py India_BESS_Database_Model.xlsx 180
```
- `data/projects_base.json` – one record per winning award (bidder mapped from `source/Renewable_All_Bids_Master.xlsx`); regenerate with `tools/extract_base.py`.
- `tools/storage_fill.py` – storage for awards whose tender states none (disclosed > ratio > zero), removals, FY/segment/tariff fixes.
- `tools/splits.py`, `tools/model.py` (Operational + Model), `tools/cea_notes.py` – sheet builders.
- `tools/compare.py` – cell-by-cell diff of two workbooks (regression check; `--nofill` on the builder reproduces the pre-fill version).
