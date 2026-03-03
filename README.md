# Baseball Team Manager

This repository contains the **object-oriented** version of the Baseball Team Manager case study.  
(Section 4 is not included.)

## Project Files
```
baseball_team_manager/
  README.md
  ui.py
  objects.py
  db.py
  players.csv
```

## Requirements
- Python 3.x (3.10+ recommended)
- No external packages needed

## `players.csv` Format
The program uses a `players.csv` file in the **same folder** as `ui.py` with **4 columns per row**:

```
full_name,pos,ab,hits
Tommy La Stella,3B,1316,360
...
```

**Important:** The program expects **data rows only** (no header row).  
If you include a header, it will be treated like a row and skipped because `ab`/`hits` won’t parse as integers.

## How to Run
From the `baseball_team_manager/` folder:

```bash
python ui.py
```

## Notes
- If `players.csv` is missing, the program starts with an empty lineup.
- Batting average rules:
  - `avg = hits / ab`
  - if `ab == 0`, `avg = 0.0`
  - displayed with 3 decimal places
