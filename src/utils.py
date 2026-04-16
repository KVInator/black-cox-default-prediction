from pathlib import Path
import pandas as pd

from src.config import INPUT_DIR, FIGURES_DIR, TABLES_DIR


REQUIRED_SCENARIO_COLUMNS = [
    "scenario_name",
    "V0",
    "B0",
    "mu",
    "sigma",
    "r0",
    "T",
    "n_steps",
    "n_paths",
]


def ensure_dir(path):
    Path(path).mkdir(parents=True, exist_ok=True)


def ensure_project_dirs():
    ensure_dir(INPUT_DIR)
    ensure_dir(FIGURES_DIR)
    ensure_dir(TABLES_DIR)


def load_scenarios(path=None):
    scenario_path = Path(path) if path is not None else INPUT_DIR / "firm_scenarios.csv"
    df = pd.read_csv(scenario_path)
    missing = [col for col in REQUIRED_SCENARIO_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns in scenario file: {missing}")
    return df


def get_focal_scenario(df, scenario_name="base_case"):
    matched = df[df["scenario_name"] == scenario_name]
    if not matched.empty:
        return matched.iloc[0].to_dict()
    return df.iloc[0].to_dict()


def save_table(df, filename):
    output_path = TABLES_DIR / filename
    df.to_csv(output_path, index=False)
    return output_path


def save_pivot_table(df, filename):
    output_path = TABLES_DIR / filename
    df.to_csv(output_path)
    return output_path