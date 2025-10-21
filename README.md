# Wake-aware CF → Expansion & Revenue (toy demo)

**Author:** Mehran Tayefinasrabad  
**GitHub:** https://github.com/Mehrantnasr/wake-cf-expansion-demo  
**Affiliation:** PhD applicant (international student)

---

## Summary (English)
This repository shows how wind-farm wakes can reduce capacity factor (CF) and change simple planning signals such as optimal capacity and energy-only revenue. It implements two peer‑reviewed wake models — **Jensen / PARK** and **Gaussian (Bastankhah with Niayifar TI growth)** — validates them with small plots, and provides a compact PyPSA toy for baseline vs. wake scenarios. The code is short and reproducible.

**Contents**
- `src/wake_formulas.py` – Jensen & Gaussian (Niayifar) wake formulas + simple superposition
- `src/demo_validate.py` – validation plots: centerline recovery and k* vs TI
- `src/demo_cf_revenue.py` – 2‑turbine inline demo: CF & simple revenue proxy (price × energy)
- `run.py` – PyPSA one‑bus expansion (baseline vs wake) [optional, needs solver]
- `requirements.txt` – Python dependencies
- `outputs/` – sample PNG/TXT results (created by demos)


**Quick start (demos; no solver)**
```bash
python -m venv .venv
# Linux/Mac
source .venv/bin/activate
# Windows (PowerShell)
.venv\Scripts\Activate.ps1

pip install -r requirements.txt

python -m src.demo_validate
python -m src.demo_cf_revenue
```

**Optional PyPSA toy (needs solver)**
Install GLPK (examples): `conda install -c conda-forge glpk`  |  `sudo apt-get install glpk-utils`  |  `brew install glpk`  
Then:
```bash
python run.py
```

---

## License
MIT — see `LICENSE`.