import pandas as pd
import os, shutil

SRC_DIR  = os.path.dirname(os.path.abspath(__file__))   # same folder as this script
DATA_DIR = os.path.join(SRC_DIR, "data")


FILES = ["users.csv", "flights.csv", "hotels.csv"]

for fname in FILES:
    src  = os.path.join(SRC_DIR, fname)
    dest = os.path.join(DATA_DIR, fname)
    if os.path.abspath(src) != os.path.abspath(dest):
        shutil.copy2(src, dest)

# ── quick validation & preview ──────────────────────────────────────────────
users   = pd.read_csv(f"{DATA_DIR}/users.csv")
flights = pd.read_csv(f"{DATA_DIR}/flights.csv")
hotels  = pd.read_csv(f"{DATA_DIR}/hotels.csv")


