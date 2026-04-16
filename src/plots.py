from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt


def _finalize_plot(outpath):
    outpath = Path(outpath)
    outpath.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout()
    plt.savefig(outpath, dpi=300, bbox_inches="tight")
    plt.close()


def plot_sample_paths(times, asset_paths, barrier_paths, title, outpath, n_show=25):
    plt.figure(figsize=(10, 6))

    n_show = min(n_show, asset_paths.shape[0])
    for i in range(n_show):
        plt.plot(times, asset_paths[i], linewidth=1, alpha=0.8)

    if barrier_paths.ndim == 2:
        barrier = barrier_paths.mean(axis=0)
    else:
        barrier = barrier_paths

    plt.plot(times, barrier, linewidth=2, label="Default barrier")
    plt.xlabel("Time (years)")
    plt.ylabel("Firm asset value")
    plt.title(title)
    plt.legend()

    _finalize_plot(outpath)


def plot_metric_curve(df, x_col, y_cols, labels, title, xlabel, ylabel, outpath):
    plt.figure(figsize=(9, 5.5))

    x = df[x_col].values
    for y_col, label in zip(y_cols, labels):
        plt.plot(x, df[y_col].values, marker="o", linewidth=2, label=label)

    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.title(title)
    plt.legend()

    _finalize_plot(outpath)


def plot_convergence(checkpoints, estimates, final_estimate, title, outpath):
    plt.figure(figsize=(9, 5.5))

    plt.plot(checkpoints, estimates, linewidth=2, label="Running estimate")
    plt.axhline(final_estimate, linestyle="--", linewidth=1.5, label="Final estimate")

    plt.xlabel("Number of simulated paths")
    plt.ylabel("Estimated early default probability")
    plt.title(title)
    plt.legend()

    _finalize_plot(outpath)


def plot_heatmap(pivot_df, title, xlabel, ylabel, colorbar_label, outpath):
    plt.figure(figsize=(9, 6))

    values = pivot_df.values
    plt.imshow(values, aspect="auto", origin="lower")

    plt.xticks(range(len(pivot_df.columns)), [f"{x:.2f}" for x in pivot_df.columns])
    plt.yticks(range(len(pivot_df.index)), [f"{y:.2f}" for y in pivot_df.index])

    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.title(title)

    cbar = plt.colorbar()
    cbar.set_label(colorbar_label)

    _finalize_plot(outpath)