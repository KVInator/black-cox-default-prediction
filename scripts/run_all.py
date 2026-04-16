from pathlib import Path
import subprocess
import sys

ROOT_DIR = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT_DIR / "scripts"

SCRIPT_SEQUENCE = [
    "run_baseline.py",
    "run_volatility_sweep.py",
    "run_rate_sensitivity.py",
    "run_stochastic_volatility.py",
]


def main():
    for script_name in SCRIPT_SEQUENCE:
        script_path = SCRIPTS_DIR / script_name
        print(f"\nRunning {script_name} ...")
        subprocess.run([sys.executable, str(script_path)], check=True)

    print("\nAll experiments completed successfully.")


if __name__ == "__main__":
    main()