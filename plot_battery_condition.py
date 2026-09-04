#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["matplotlib>=3.8"]
# ///
"""Plot battery max capacity and cycle count over time from the SQLite database.

Usage:
    ./plot_battery_condition.py [DB_PATH] [-o OUTPUT.png]
"""

import argparse
import sqlite3
from collections.abc import Sequence
from datetime import datetime
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.axes import Axes

# Reference palette, light-mode categorical slots 1 and 2.
CAPACITY_COLOR: str = "#2a78d6"
CYCLES_COLOR: str = "#eb6834"
INK_PRIMARY: str = "#0b0b0b"
INK_SECONDARY: str = "#52514e"
SURFACE: str = "#ffffff"
GRID: str = "#dedddb"

QUERY: str = """
SELECT date, cycle_count, max_capacity
FROM battery_condition
WHERE max_capacity IS NOT NULL AND cycle_count IS NOT NULL
ORDER BY date
"""


def read_rows(db_path: Path) -> tuple[list[datetime], list[float], list[int]]:
    """Return (dates, max_capacity, cycle_count) from the database."""
    with sqlite3.connect(f"file:{db_path}?mode=ro", uri=True) as conn:
        rows = conn.execute(QUERY).fetchall()

    if not rows:
        raise SystemExit(f"No rows found in {db_path}")

    # Offsets shift with DST, so drop the tzinfo and keep local wall-clock time.
    dates = [datetime.fromisoformat(r[0]).replace(tzinfo=None) for r in rows]
    cycles = [r[1] for r in rows]
    capacity = [r[2] for r in rows]
    return dates, capacity, cycles


def style() -> None:
    """FiveThirtyEight, but on a white background."""
    plt.style.use("fivethirtyeight")
    plt.rcParams.update(
        {
            "figure.facecolor": SURFACE,
            "axes.facecolor": SURFACE,
            "savefig.facecolor": SURFACE,
            "axes.edgecolor": SURFACE,
            "axes.grid": True,
            "grid.color": GRID,
            "grid.linewidth": 1.0,
            "lines.linewidth": 2.0,
            "text.color": INK_PRIMARY,
            "axes.labelcolor": INK_SECONDARY,
            "xtick.color": INK_SECONDARY,
            "ytick.color": INK_SECONDARY,
            "xtick.labelsize": 10,
            "ytick.labelsize": 10,
            "axes.titlesize": 13,
            "axes.titleweight": "bold",
            "font.size": 11,
        }
    )


def annotate_last(
    ax: Axes,
    x: Sequence[datetime],
    y: Sequence[float],
    color: str,
    fmt: str,
) -> None:
    """Direct-label the most recent point instead of a legend."""
    ax.plot(x[-1], y[-1], marker="o", markersize=8, color=color, zorder=5)
    ax.annotate(
        fmt.format(y[-1]),
        xy=(x[-1], y[-1]),
        xytext=(8, 0),
        textcoords="offset points",
        va="center",
        ha="left",
        fontsize=11,
        fontweight="bold",
        color=INK_PRIMARY,
        clip_on=False,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "db",
        nargs="?",
        default=Path(__file__).parent / "battery_condition.db",
        type=Path,
        help="path to the battery_condition SQLite database",
    )
    parser.add_argument(
        "-o", "--output", type=Path, help="save to a file instead of showing a window"
    )
    args = parser.parse_args()

    dates, capacity, cycles = read_rows(args.db)
    style()

    fig, (ax_cap, ax_cyc) = plt.subplots(2, 1, sharex=True, figsize=(11, 7.5))
    fig.subplots_adjust(left=0.085, right=0.93, top=0.86, bottom=0.07, hspace=0.28)

    ax_cap.plot(dates, capacity, color=CAPACITY_COLOR, solid_capstyle="round")
    ax_cap.set_title("Maximum capacity", loc="left", color=INK_PRIMARY)
    ax_cap.set_ylabel("% of original")
    ax_cap.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    annotate_last(ax_cap, dates, capacity, CAPACITY_COLOR, "{:.0f}%")

    ax_cyc.plot(dates, cycles, color=CYCLES_COLOR, solid_capstyle="round")
    ax_cyc.set_title("Cycle count", loc="left", color=INK_PRIMARY)
    ax_cyc.set_ylabel("cycles")
    annotate_last(ax_cyc, dates, cycles, CYCLES_COLOR, "{:,.0f}")

    for ax in (ax_cap, ax_cyc):
        ax.grid(axis="y", color=GRID, linewidth=1.0)
        ax.grid(axis="x", visible=False)
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.tick_params(length=0)
        # Room on the right for the direct label.
        ax.margins(x=0.04)

    ax_cyc.xaxis.set_major_locator(mdates.YearLocator())
    ax_cyc.xaxis.set_minor_locator(mdates.MonthLocator(bymonth=(1, 4, 7, 10)))
    ax_cyc.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))

    fig.suptitle(
        "Battery health over time",
        x=0.085,
        y=0.985,
        ha="left",
        va="top",
        fontsize=17,
        fontweight="bold",
    )
    fig.text(
        0.085,
        0.928,
        f"{dates[0]:%b %Y} – {dates[-1]:%b %Y} · {len(dates):,} readings",
        ha="left",
        va="top",
        fontsize=11,
        color=INK_SECONDARY,
    )
    if args.output:
        fig.savefig(args.output, dpi=150)
        print(f"Wrote {args.output}")
    else:
        plt.show()


if __name__ == "__main__":
    main()
