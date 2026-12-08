"""Load the input data. Public datasets are downloaded once and cached in data/raw/."""
from pathlib import Path
import urllib.request
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
INPUTS = ROOT / "data" / "inputs"
FIGURES = ROOT / "figures"

# Our World in Data energy dataset (electricity series come from Ember and the Energy Institute).
OWID_URL = "https://raw.githubusercontent.com/owid/energy-data/master/owid-energy-data.csv"


def owid_energy() -> pd.DataFrame:
    path = RAW / "owid-energy-data.csv"
    if not path.exists():
        RAW.mkdir(parents=True, exist_ok=True)
        print("Downloading OWID energy data...")
        urllib.request.urlretrieve(OWID_URL, path)
    return pd.read_csv(path)


def inputs(name: str) -> pd.DataFrame:
    """Read one of the small, hand-collected tables in data/inputs/ (each row cites its source)."""
    return pd.read_csv(INPUTS / f"{name}.csv")
