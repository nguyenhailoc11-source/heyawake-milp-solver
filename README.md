# Automated Solver for Heyawake Logic Puzzles via MILP

[![Gurobi MILP Solver](https://github.com/nguyenhailoc11-source/heyawake-milp-solver/actions/workflows/ci.yml/badge.svg)](https://github.com/nguyenhailoc11-source/heyawake-milp-solver/actions/workflows/ci.yml)
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/nguyenhailoc11-source/heyawake-milp-solver/blob/main/notebooks/Heyawake_MILP_Solver_Demo.ipynb)
![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![Gurobi](https://img.shields.io/badge/Solver-Gurobi%20(%60gurobipy%60)-EE3524)
![Optimization](https://img.shields.io/badge/Domain-Mixed--Integer%20Programming%20%26%20Network%20Flow-0F172A)

An exact mathematical optimization solver for **Heyawake** (*"Divided Rooms"*), an NP-complete grid-based logic puzzle published by Nikoli. Developed as part of the *Mathematical Optimization* coursework at **VNU University of Science (VNU-HUS)**.

This project translates all spatial and topological rules of Heyawake—including **global orthogonal white-cell connectivity**—into an exact **Binary Mixed-Integer Programming + Single-Commodity Network Flow** model solved via `gurobipy`.

---

## 1. Problem Rules

Given an $N \times N$ grid partitioned into rectangular **rooms** $\mathcal{R} = \{R_0, R_1, \dots, R_{m-1}\}$ (some annotated with a non-negative integer clue $k_r$), determine which cells to shade **black** so that four rules hold simultaneously:

1. **No Adjacent Black Cells**: Two black cells cannot share an orthogonal (horizontal or vertical) edge.
2. **Room Quotas**: Any room $R_r$ containing a clue number $k_r$ must contain **exactly** $k_r$ black cells. Rooms without a clue may contain any number of black cells.
3. **Global White Connectivity**: All unshaded (**white**) cells across the entire board must form a **single orthogonally connected component** (no isolated white pockets).
4. **Room-Boundary Span Limit**: No contiguous horizontal or vertical line of white cells may stretch across **3 or more rooms** (i.e., cross two or more room borders without being interrupted by at least one black cell).

---

## 2. Mathematical Formulation

### Decision Variables

- **Cell Shading** ($i, j \in \{0, \dots, N-1\}$):
  $$x_{i,j} = \begin{cases} 1 & \text{if cell } (i, j) \text{ is shaded black} \\ 0 & \text{if cell } (i, j) \text{ is unshaded white} \end{cases}$$

- **Flow Root Indicator** ($i, j \in \{0, \dots, N-1\}$):
  $$r_{i,j} = \begin{cases} 1 & \text{if cell } (i, j) \text{ is selected as the unique white source node} \\ 0 & \text{otherwise} \end{cases}$$

- **Directed Network Flow** (for every directed orthogonal grid edge $((i,j), (k,l)) \in \mathcal{E}$):
  $$f_{i,j,k,l} \ge 0$$

---

### System of Constraints

#### (1) Orthogonal Black-Cell Non-Adjacency
$$x_{i,j} + x_{i,j+1} \le 1 \quad \forall i \in [0, N-1],\; j \in [0, N-2]$$
$$x_{i,j} + x_{i+1,j} \le 1 \quad \forall i \in [0, N-2],\; j \in [0, N-1]$$

#### (2) Room Black-Cell Quotas
$$\sum_{(i,j) \in R_r} x_{i,j} = k_r \quad \forall R_r \in \mathcal{R} \text{ with specified clue } k_r$$

#### (3) Single-Commodity Network Flow for Global White Connectivity
To enforce topological connectivity without exponential subtour-elimination cuts on initialization, one white cell is chosen as a **flow root** supplying $W - 1$ units of flow (where $W = \sum_{i,j} (1 - x_{i,j})$ is the total white-cell count), and every non-root white cell absorbs $1$ unit:

$$\sum_{i=0}^{N-1} \sum_{j=0}^{N-1} r_{i,j} = 1, \qquad r_{i,j} \le 1 - x_{i,j} \quad \forall (i,j)$$

$$f_{i,j,k,l} \le M(1 - x_{i,j}), \qquad f_{i,j,k,l} \le M(1 - x_{k,l}) \quad \forall ((i,j),(k,l)) \in \mathcal{E}, \quad M = N^2$$

$$\sum_{(k,l) \in \mathcal{N}(i,j)} f_{i,j,k,l} - \sum_{(k,l) \in \mathcal{N}(i,j)} f_{k,l,i,j} = (1 - x_{i,j}) - W \cdot r_{i,j} \quad \forall (i,j)$$

> **Why this works**: Black cells ($x_{i,j} = 1$) cannot carry incoming or outgoing flow ($f = 0$) and have zero net demand. Every white cell must receive a valid flow path from the single white root $r_{i,j} = 1$, mathematically guaranteeing a single connected white component.

#### (4) Room-Boundary Span Constraints
For every row $i$ and interval $[l, r]$ spanning at least $3$ distinct rooms ($|\{\text{room}(i, j) : l \le j \le r\}| \ge 3$):
$$\sum_{j=l}^{r} x_{i,j} \ge 1$$

Analogously, for every column $j$ and interval $[t, b]$ spanning at least $3$ distinct rooms ($|\{\text{room}(i, j) : t \le i \le b\}| \ge 3$):
$$\sum_{i=t}^{b} x_{i,j} \ge 1$$

---

## 3. Solved Benchmark Visualizations

Both benchmark instances below admit a **unique** feasible & optimal solution verified by the MILP + Network Flow formulation:

### Test Case 1 — $6 \times 6$ Grid (12 Rooms)
![Test Case 1 Solution](./assets/testcase1_comparison.svg)

### Test Case 2 — $6 \times 6$ Grid (13 Rooms)
![Test Case 2 Solution](./assets/testcase2_comparison.svg)

---

## 4. Repository Structure & Quickstart

```text
heyawake-milp-solver/
├── assets/
│   ├── testcase1_comparison.svg   # Puzzle vs. Optimal Solution diagram (12 rooms)
│   └── testcase2_comparison.svg   # Puzzle vs. Optimal Solution diagram (13 rooms)
├── examples/
│   └── run_puzzles.py             # CLI runner for Test Case 1 and Test Case 2
├── src/
│   ├── __init__.py
│   └── heyawake_solver.py         # Core Gurobi MILP + Network Flow formulation
├── requirements.txt
└── README.md
```

### Prerequisites
- Python 3.9+
- `gurobipy` (a free size-limited pip license works out-of-the-box for $6 \times 6$ grids; larger grids can use a free [Gurobi Academic License](https://www.gurobi.com/academia/academic-program-and-licenses/)).

### Installation & Execution
```bash
pip install -r requirements.txt

# Run both 6x6 benchmark puzzles
python examples/run_puzzles.py --case all

# Or solve a specific test case
python examples/run_puzzles.py --case 2
```

---

## 5. Key Pedagogical Takeaways

- **Linearizing Spatial Logic**: Combinatorial rules like *"no two adjacent black cells"* and *"no white stripe crosses two room borders"* reduce cleanly to sparse linear inequalities over binary variables.
- **Encoding Graph Connectivity in MILP**: Local degree constraints alone cannot prevent disconnected white cycles/islands. Embedding a **Single-Commodity Network Flow** subproblem provides a compact, polynomial-size ($O(N^2)$ variables and constraints) certificate of global graph connectivity.

---

## Authors & Credits

Co-formulated by **Group 19** — *Faculty of Mathematics, Mechanics and Informatics, VNU University of Science (VNU-HUS)*:
- **Nguyen Hai Loc** — K68A2 Mathematics & Computer Science
- **Tran Manh Toan** — K68A2 Mathematics & Computer Science
- **Tran Quang Vu** — K68A2 Mathematics & Computer Science
