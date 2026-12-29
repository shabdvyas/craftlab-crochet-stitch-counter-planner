#!/usr/bin/env python3
"""
CraftLab Crochet Stitch Counter & Planner
Estimate stitches, yarn, stripes and hours for a crochet blanket.
Author: Shabd Vyas
"""
from dataclasses import dataclass
import math

# Approximate yarn (metres) used by one stitch of each type, DK yarn.
STITCH_YARN_M = {
    "chain": 0.010,
    "slip": 0.008,
    "single": 0.018,
    "half_double": 0.026,
    "double": 0.034,
    "treble": 0.046,
}
STITCH_HEIGHT_CM = {
    "chain": 0.4, "slip": 0.3, "single": 0.8,
    "half_double": 1.2, "double": 1.7, "treble": 2.4,
}


@dataclass
class BlanketPlan:
    width_cm: float
    length_cm: float
    stitch: str
    stitches_per_10cm: float
    seconds_per_stitch: float = 4.0

    def __post_init__(self):
        if self.stitch not in STITCH_YARN_M:
            raise ValueError(f"Unknown stitch: {self.stitch}")


def stitches_per_row(plan):
    return math.ceil(plan.width_cm / 10 * plan.stitches_per_10cm)


def row_count(plan):
    return math.ceil(plan.length_cm / STITCH_HEIGHT_CM[plan.stitch])


def total_stitches(plan):
    return stitches_per_row(plan) * row_count(plan)


def foundation_chain(plan):
    """Turning chain adds roughly 1-3 chains depending on stitch height."""
    turning = {"single": 1, "half_double": 2, "double": 3, "treble": 4}
    return stitches_per_row(plan) + turning.get(plan.stitch, 1)


def yarn_metres(plan):
    return total_stitches(plan) * STITCH_YARN_M[plan.stitch]


def time_hours(plan):
    return total_stitches(plan) * plan.seconds_per_stitch / 3600


def stripe_plan(rows, colours, rows_per_stripe=4):
    """Return [(colour, row_range), ...] cycling through colours."""
    plan, row, idx = [], 1, 0
    while row <= rows:
        end = min(row + rows_per_stripe - 1, rows)
        plan.append((colours[idx % len(colours)], row, end))
        row, idx = end + 1, idx + 1
    return plan


def yarn_per_colour(plan, colours, rows_per_stripe=4):
    rows = row_count(plan)
    per_row_m = stitches_per_row(plan) * STITCH_YARN_M[plan.stitch]
    usage = {c: 0.0 for c in colours}
    for colour, start, end in stripe_plan(rows, colours, rows_per_stripe):
        usage[colour] += (end - start + 1) * per_row_m
    return usage


def compare_stitches(width_cm, length_cm, gauge):
    rows = []
    for stitch in ("single", "half_double", "double", "treble"):
        p = BlanketPlan(width_cm, length_cm, stitch, gauge)
        rows.append((stitch, total_stitches(p), yarn_metres(p), time_hours(p)))
    return rows


def demo():
    plan = BlanketPlan(90, 120, "double", stitches_per_10cm=14)
    colours = ["Cream", "Terracotta", "Sage"]
    print("=== CraftLab Crochet Stitch Counter & Planner ===")
    print(f"Blanket {plan.width_cm} x {plan.length_cm} cm, {plan.stitch} crochet")
    print(f"Foundation chain: {foundation_chain(plan)}")
    print(f"Stitches/row: {stitches_per_row(plan)} | Rows: {row_count(plan)} "
          f"| Total: {total_stitches(plan):,}")
    print(f"Yarn: {yarn_metres(plan):.0f} m | Time: {time_hours(plan):.1f} hours")
    print("\nStripes (4 rows each):")
    for colour, start, end in stripe_plan(row_count(plan), colours):
        print(f"  Rows {start:>3}-{end:<3} {colour}")
    print("\nYarn per colour:")
    for colour, metres in yarn_per_colour(plan, colours).items():
        print(f"  {colour:<12} {metres:6.0f} m  ({math.ceil(metres / 100)} x 100 m balls)")
    print("\nStitch comparison for the same blanket:")
    for stitch, sts, metres, hours in compare_stitches(90, 120, 14):
        print(f"  {stitch:<12} {sts:>7,} sts  {metres:5.0f} m  {hours:5.1f} h")


if __name__ == "__main__":
    demo()
