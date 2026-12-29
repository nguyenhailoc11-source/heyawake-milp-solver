"""
Automated Solver for Heyawake Logic Puzzles via Binary MILP & Network Flow.

Authors (Group 19 — K68A2 Mathematics & Computer Science, VNU-HUS):
- Nguyen Hai Loc
- Tran Manh Toan
- Tran Quang Vu
"""

from typing import List, Optional, Sequence, Tuple
import gurobipy as gp
from gurobipy import GRB

Cell = Tuple[int, int]


def _orthogonal_neighbors(i: int, j: int, n: int) -> List[Cell]:
    """Return orthogonally adjacent grid coordinates within an n x n board."""
    neighbors: List[Cell] = []
    if i > 0:
        neighbors.append((i - 1, j))
    if i < n - 1:
        neighbors.append((i + 1, j))
    if j > 0:
        neighbors.append((i, j - 1))
    if j < n - 1:
        neighbors.append((i, j + 1))
    return neighbors


def solve_heyawake(
    n: int,
    rooms: Sequence[Sequence[Cell]],
    room_number: Sequence[Optional[int]],
    verbose: bool = True,
) -> Optional[List[List[int]]]:
    """
    Solve an n x n Heyawake puzzle instance via Gurobi Optimization.

    Parameters
    ----------
    n : int
        Board dimension (n x n grid).
    rooms : Sequence[Sequence[Tuple[int, int]]]
        Partition of all grid cells into rectangular rooms.
    room_number : Sequence[Optional[int]]
        Required black-cell count for each room, or None if unconstrained.
    verbose : bool, default=True
        Whether to enable Gurobi solver console logging and print the board.

    Returns
    -------
    Optional[List[List[int]]]
        2D binary grid (1 = shaded/black, 0 = unshaded/white) if feasible,
        otherwise None.
    """
    if len(rooms) != len(room_number):
        raise ValueError("Length of `rooms` and `room_number` must match.")

    room_id = [[-1] * n for _ in range(n)]
    for r_idx, room in enumerate(rooms):
        for i, j in room:
            if room_id[i][j] != -1:
                raise ValueError(f"Cell {(i, j)} is assigned to multiple rooms.")
            room_id[i][j] = r_idx

    for i in range(n):
        for j in range(n):
            if room_id[i][j] == -1:
                raise ValueError(f"Cell {(i, j)} does not belong to any room.")

    model = gp.Model("Heyawake")
    model.Params.OutputFlag = 1 if verbose else 0

    # 1. Decision variables: x[i, j] = 1 if cell (i, j) is shaded (black), 0 if white
    x = model.addVars(
        [(i, j) for i in range(n) for j in range(n)],
        vtype=GRB.BINARY,
        name="x",
    )

    # 2. Constraint 1 — Orthogonal non-adjacency of black cells
    for i in range(n):
        for j in range(n - 1):
            model.addConstr(x[i, j] + x[i, j + 1] <= 1, name=f"adj_h_{i}_{j}")
    for i in range(n - 1):
        for j in range(n):
            model.addConstr(x[i, j] + x[i + 1, j] <= 1, name=f"adj_v_{i}_{j}")

    # 3. Constraint 2 — Room black-cell quotas
    for r_idx, k in enumerate(room_number):
        if k is not None:
            model.addConstr(
                gp.quicksum(x[i, j] for (i, j) in rooms[r_idx]) == k,
                name=f"room_{r_idx}_quota",
            )

    # 4. Constraint 3 — Global orthogonal connectivity of white cells (Single-Commodity Flow)
    big_m = n * n
    r_root = model.addVars(
        [(i, j) for i in range(n) for j in range(n)],
        vtype=GRB.BINARY,
        name="r",
    )

    # Select exactly one white cell as the flow source (root)
    model.addConstr(
        gp.quicksum(r_root[i, j] for i in range(n) for j in range(n)) == 1,
        name="unique_root",
    )
    for i in range(n):
        for j in range(n):
            model.addConstr(r_root[i, j] <= 1 - x[i, j], name=f"white_root_{i}_{j}")

    edges = [
        (i, j, k, l)
        for i in range(n)
        for j in range(n)
        for (k, l) in _orthogonal_neighbors(i, j, n)
    ]
    f = model.addVars(edges, lb=0.0, vtype=GRB.CONTINUOUS, name="f")

    # Flow can only traverse edges whose endpoints are both white
    for i, j, k, l in edges:
        model.addConstr(f[i, j, k, l] <= big_m * (1 - x[i, j]))
        model.addConstr(f[i, j, k, l] <= big_m * (1 - x[k, l]))

    total_white = gp.quicksum(1 - x[i, j] for i in range(n) for j in range(n))

    # Flow conservation: non-root white cells absorb 1 unit; root supplies (W - 1) units
    for i in range(n):
        for j in range(n):
            inflow = gp.quicksum(
                f[k, l, i, j] for (k, l) in _orthogonal_neighbors(i, j, n)
            )
            outflow = gp.quicksum(
                f[i, j, k, l] for (k, l) in _orthogonal_neighbors(i, j, n)
            )
            model.addConstr(
                outflow - inflow == (1 - x[i, j]) - total_white * r_root[i, j],
                name=f"flow_balance_{i}_{j}",
            )

    # 5. Constraint 4 — No contiguous white stripe may span >= 3 distinct rooms
    for i in range(n):
        for left in range(n):
            rooms_seen = set()
            for right in range(left, n):
                rooms_seen.add(room_id[i][right])
                if len(rooms_seen) >= 3:
                    model.addConstr(
                        gp.quicksum(x[i, j] for j in range(left, right + 1)) >= 1,
                        name=f"row_span_{i}_{left}_{right}",
                    )

    for j in range(n):
        for top in range(n):
            rooms_seen = set()
            for bottom in range(top, n):
                rooms_seen.add(room_id[bottom][j])
                if len(rooms_seen) >= 3:
                    model.addConstr(
                        gp.quicksum(x[i, j] for i in range(top, bottom + 1)) >= 1,
                        name=f"col_span_{j}_{top}_{bottom}",
                    )

    model.optimize()

    if model.status == GRB.OPTIMAL:
        solution = [
            [int(round(x[i, j].X)) for j in range(n)]
            for i in range(n)
        ]
        if verbose:
            print_solution(solution, room_id)
        return solution

    if verbose:
        print("No feasible solution found.")
    return None


def print_solution(solution: Sequence[Sequence[int]], room_id: Sequence[Sequence[int]]) -> None:
    """Pretty-print a solved Heyawake grid to the terminal."""
    n = len(solution)
    print("\nOptimal Solution (■ = Black, □<room_id> = White):")
    for i in range(n):
        tokens = []
        for j in range(n):
            if solution[i][j] == 1:
                tokens.append("■  ")
            else:
                tokens.append(f"□{room_id[i][j]:<2d}")
        print(" ".join(tokens))
