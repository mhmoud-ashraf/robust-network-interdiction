"""Render the worked example and the historical large-instance comparison."""

import csv
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).with_name("results")


def plot():
    with (ROOT / "history.csv").open() as stream:
        case = [r for r in csv.DictReader(stream) if
                (r["family"], r["followers"], r["replication"], r["budget"]) == ("1", "3", "1", "5")]
    with (ROOT / "archive.csv").open() as stream:
        large = [r for r in csv.DictReader(stream) if r["family"] == "5" and r["budget"] == "500"]
    plt.rcParams.update({"svg.fonttype": "none", "svg.hashsalt": "flow"})
    fig, (left, right) = plt.subplots(1, 2, figsize=(11.5, 4.4))
    fig.subplots_adjust(left=.06, right=.97, top=.75, bottom=.18, wspace=.27)
    navy, teal, orange = "#1a3650", "#007569", "#b74a24"
    for ax, title, subtitle in [
        (left, "Closing the optimality gap", "Verified run   /   3 followers   /   Budget 5"),
        (right, "Best feasible flow found", "Archived runs   /   Family 5   /   Budget 500"),
    ]:
        ax.text(0, 1.23, title, transform=ax.transAxes, fontsize=15, color=navy, weight="bold")
        ax.text(0, 1.10, subtitle, transform=ax.transAxes, fontsize=10, color="#496178")
        ax.spines[:].set_visible(False)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#dde5ec")
        ax.tick_params(length=0, pad=6)
    steps = [int(row["iteration"]) for row in case]
    for field, color in [("upper", orange), ("lower", teal)]:
        values = [float(row[field]) for row in case]
        left.plot(steps, values, marker="o", lw=2.5, color=color)
        left.annotate(f"{field.title()} bound  {values[0]:g}", (1, values[0]),
                      xytext=(9, 7 if field == "upper" else -10), textcoords="offset points", color=color, weight="bold")
    left.annotate(case[-1]["upper"], (steps[-1], float(case[-1]["upper"])), xytext=(7, -3), textcoords="offset points", weight="bold")
    left.set(xticks=steps, xlabel="CCG iteration", xlim=(.9, steps[-1]+.23), ylim=(-8, 77))
    for delta, field, label, color in [(-.18, "full_upper", "Full model", navy),
                                        (.18, "ccg_upper", "CCG", teal)]:
        bars = right.bar([i + delta for i in range(len(large))],
                         [float(r[field]) for r in large], .34, label=label, color=color)
        right.bar_label(bars, labels=[f"{bar.get_height():,.0f}" for bar in bars],
                        fontsize=9, padding=3)
    right.set_xticks(range(len(large)), [r["followers"] for r in large])
    right.set(ylim=(0, 65000), xlabel="Followers")
    right.set_yticks([0, 20000, 40000], ["0", "20k", "40k"])
    right.legend(loc="upper center", frameon=False, ncol=2)
    fig.savefig(ROOT / "comparison.svg", metadata={"Date": None})
    plt.close(fig)


if __name__ == "__main__":
    plot()
