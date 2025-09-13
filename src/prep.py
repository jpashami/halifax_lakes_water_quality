import pathlib
from typing import Dict, Tuple

import numpy as np
import pandas as pd
import yaml


BASE_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "Beach_Water_Quality_3154524762510604513.csv"
CONFIG_FILE = BASE_DIR / "config.yaml"


def load_config() -> Dict:
    """Load YAML configuration.

    Returns:
        Dict: Configuration dictionary with thresholds and column names.
    """
    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def _infer_season(month: int, swim_season_months: list) -> str:
    return "Swim" if int(month) in set(swim_season_months) else "Off"


def load_and_prepare(config: Dict | None = None) -> Tuple[pd.DataFrame, Dict]:
    """Load CSV and derive commonly used analytical fields.

    This function is intentionally lightweight for first-run usability. It parses
    dates, validates units, and derives threshold flags, temporal keys, and a
    coarse season flag. Rolling geometric mean windows can be added later.

    Args:
        config (Dict | None): Optional injected config. If None, loads from file.

    Returns:
        Tuple[pd.DataFrame, Dict]: Prepared dataframe and the configuration used.
    """
    cfg = config or load_config()

    df = pd.read_csv(DATA_FILE)

    # Normalize and parse
    date_col = cfg.get("date_column", "SAMPLING_DATE")
    df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
    df = df.dropna(subset=[date_col])

    # Validate units
    units_expected = cfg.get("units_expected", "CFU/100mL")
    if "UNITS" in df.columns:
        df["UNITS"] = df["UNITS"].astype(str)
        df["UNITS_VALID"] = (df["UNITS"].str.strip().str.upper() == units_expected.upper())
    else:
        df["UNITS_VALID"] = True

    # Temporal fields
    df["DATE"] = df[date_col]
    df["YEAR"] = df["DATE"].dt.year
    df["MONTH"] = df["DATE"].dt.month
    df["WEEK"] = df["DATE"].dt.isocalendar().week.astype(int)
    df["SEASON"] = df["MONTH"].apply(lambda m: _infer_season(m, cfg.get("swim_season_months", [5, 6, 7, 8, 9])))

    # Threshold flags
    single_thr = float(cfg.get("single_sample_threshold", 70))
    gm_thr = float(cfg.get("geometric_mean_threshold", 35))

    if "REPORT_VALUE" in df.columns:
        df["REPORT_VALUE_NUM"] = pd.to_numeric(df["REPORT_VALUE"], errors="coerce")
        df["SINGLE_EXCEED"] = df["REPORT_VALUE_NUM"] > single_thr
    else:
        df["SINGLE_EXCEED"] = False
        df["REPORT_VALUE_NUM"] = np.nan

    if "GEOMETRIC_MEAN_VALUE" in df.columns:
        df["GEOMETRIC_MEAN_VALUE_NUM"] = pd.to_numeric(df["GEOMETRIC_MEAN_VALUE"], errors="coerce")
        df["GM_EXCEED"] = df["GEOMETRIC_MEAN_VALUE_NUM"] > gm_thr
    else:
        df["GM_EXCEED"] = False
        df["GEOMETRIC_MEAN_VALUE_NUM"] = np.nan

    # Closure and safety
    closure_col = cfg.get("closure_flag_column", "BEACH_CLOSURE_FLAG")
    if closure_col in df.columns:
        df["CLOSED"] = (pd.to_numeric(df[closure_col], errors="coerce") == 1)
    else:
        df["CLOSED"] = False

    # Safe swim day heuristic: open and not exceeding single-sample threshold
    df["SAFE_DAY"] = (~df["CLOSED"]) & (~df["SINGLE_EXCEED"].fillna(False))

    # Beach identifiers
    beach_col = cfg.get("beach_name_column", "BEACH_NAME")
    if beach_col in df.columns:
        df["BEACH"] = df[beach_col].astype(str)
    else:
        df["BEACH"] = "Unknown"

    return df, cfg


