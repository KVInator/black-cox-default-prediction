from pathlib import Path
import sys
import numpy as np

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from src.barrier import detect_default, first_default_step
from src.monte_carlo import estimate_probability


def test_default_detection():
    asset_paths = np.array([
        [120, 118, 115, 112],
        [120, 105,  99, 101],
    ])
    barrier_paths = np.array([
        [100, 100, 100, 100],
        [100, 100, 100, 100],
    ])

    defaults = detect_default(asset_paths, barrier_paths)
    assert defaults.tolist() == [False, True]


def test_first_default_step():
    asset_paths = np.array([
        [120, 118, 115, 112],
        [120, 105,  99, 101],
    ])
    barrier_paths = np.array([
        [100, 100, 100, 100],
        [100, 100, 100, 100],
    ])

    first_steps = first_default_step(asset_paths, barrier_paths)
    assert first_steps.tolist() == [-1, 2]


def test_probability_estimation():
    events = np.array([1, 0, 1, 1, 0, 1], dtype=float)
    p, se, lower, upper = estimate_probability(events)

    assert abs(p - (4 / 6)) < 1e-12
    assert se > 0
    assert 0.0 <= lower <= upper <= 1.0