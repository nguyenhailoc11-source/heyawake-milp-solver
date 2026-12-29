"""Benchmark puzzle instances (6x6 grids) for the Heyawake MILP Solver."""

import argparse
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.heyawake_solver import solve_heyawake


TEST_CASE_1 = {
    "name": "Test Case 1 (6x6 Grid, 12 Rooms)",
    "n": 6,
    "rooms": [
        [(0, 0), (0, 1)],
        [(1, 0), (2, 0), (3, 0), (4, 0)],
        [(5, 0)],
        [(0, 2), (0, 3), (0, 4), (0, 5)],
        [(1, 1), (1, 2), (1, 3), (2, 1), (2, 2), (2, 3)],
        [(1, 4), (1, 5)],
        [(3, 1), (4, 1)],
        [(3, 2), (3, 3), (4, 2), (4, 3)],
        [(5, 1), (5, 2), (5, 3)],
        [(2, 4), (3, 4)],
        [(2, 5), (3, 5)],
        [(4, 4), (4, 5), (5, 4), (5, 5)],
    ],
    "room_number": [None, None, 0, 0, 1, None, None, 1, 0, 0, None, None],
}

TEST_CASE_2 = {
    "name": "Test Case 2 (6x6 Grid, 13 Rooms)",
    "n": 6,
    "rooms": [
        [(0, 0), (1, 0)],
        [(0, 1), (0, 2), (0, 3)],
        [(0, 4), (0, 5)],
        [(1, 1)],
        [(1, 2), (1, 3), (1, 4), (2, 2), (2, 3), (2, 4), (3, 2), (3, 3), (3, 4)],
        [(1, 5)],
        [(2, 5), (3, 5), (4, 5), (5, 5)],
        [(4, 4)],
        [(4, 2), (4, 3)],
        [(5, 3), (5, 4)],
        [(5, 2)],
        [(2, 0), (2, 1)],
        [(3, 0), (3, 1), (4, 0), (4, 1), (5, 0), (5, 1)],
    ],
    "room_number": [1, 1, 0, 1, None, None, 1, 1, None, None, 1, None, 2],
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Heyawake MILP benchmark puzzles.")
    parser.add_argument(
        "--case",
        choices=["1", "2", "all"],
        default="all",
        help="Select which benchmark puzzle to solve (default: all).",
    )
    args = parser.parse_args()

    cases = []
    if args.case in ("1", "all"):
        cases.append(TEST_CASE_1)
    if args.case in ("2", "all"):
        cases.append(TEST_CASE_2)

    for case in cases:
        print("=" * 60)
        print(f"Solving: {case['name']}")
        print("=" * 60)
        solve_heyawake(case["n"], case["rooms"], case["room_number"], verbose=True)
        print()


if __name__ == "__main__":
    main()
