from pathlib import Path
import numpy as np

ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"
INPUT_DIR = DATA_DIR / "input"
RESULTS_DIR = ROOT_DIR / "results"
FIGURES_DIR = RESULTS_DIR / "figures"
TABLES_DIR = RESULTS_DIR / "tables"

DEFAULT_RANDOM_SEED = 42
DEFAULT_CONFIDENCE_Z = 1.96

DEFAULT_VOL_GRID = np.linspace(0.10, 0.25, 7)
DEFAULT_RATE_SHIFTS = np.array([0.00, 0.005, 0.010, 0.015])
DEFAULT_VOL_OF_VOL_GRID = np.array([0.05, 0.10, 0.15, 0.20])

DEFAULT_FOCAL_SCENARIO = "base_case"
SAMPLE_PATH_COUNT = 25