# 8-Puzzle AI Solver

**Heuristic Search · Algorithm Engineering · Performance Analysis**

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-Browser%20Demo-F7DF1E?logo=javascript&logoColor=black)
![Matplotlib](https://img.shields.io/badge/Matplotlib-Data%20Visualisation-11557C)
![AI](https://img.shields.io/badge/AI-Heuristic%20Search-2563EB)

An intelligent agent that solves the classical 8-puzzle using uninformed and informed state-space search. The project compares six search variants through controlled benchmarking, automated correctness tests and an interactive browser-based demonstration.

<p align="center">
  <img src="assets/demo.gif" width="850" alt="Animated eight-move solution using A* with Manhattan distance">
</p>

<p align="center">
  <a href="demo/index.html"><strong>Interactive Demo Source</strong></a> ·
  <a href="docs/Technical_Report.pdf"><strong>Technical Report</strong></a> ·
  <a href="results/benchmark_results.csv"><strong>Benchmark Data</strong></a>
</p>

## Highlights

| Metric | Result |
|---|---:|
| Reachable puzzle configurations | 181,440 |
| Search variants | 6 |
| Benchmark configurations | 8 |
| Timing trials per variant and configuration | 5 |
| Maximum optimal solution depth | 31 moves |
| Reduction in expanded nodes on the hardest test (Linear Conflict vs BFS) | 93.12% |

## Features

- Breadth-First Search (BFS), depth-limited Depth-First Search (DFS) and A* search.
- Four A* heuristics: Zero, Misplaced Tiles, Manhattan Distance and Linear Conflict.
- Inversion-parity solvability detection, input validation and solution verification.
- Interactive terminal menu, custom puzzle configurations and command-line options.
- Automated tests, repeated timing experiments, CSV exports and performance plots.
- Browser-based interactive presentation with animated solution paths and live search metrics.

## How It Works

The 8-puzzle consists of eight numbered tiles and one blank space on a 3 × 3 board. Each legal action moves the blank horizontally or vertically, with a cost of one. The objective is to reach the predefined goal using the fewest moves.

States are represented as immutable tuples of nine integers, with zero representing the blank. The agent checks inversion parity before searching to reject unreachable configurations.

<p align="center">
  <img src="docs/figures/state_space_tree.png" width="740" alt="Partial state-space tree showing legal moves, repeated states and the goal">
</p>

### Search Algorithms

| Algorithm | Selection strategy | Frontier | Optimal solution guaranteed? |
|---|---|---|---|
| BFS | Shallowest node first | FIFO queue | Yes, with unit costs and no cutoff |
| Depth-limited DFS | Deepest node first within the limit | LIFO stack | No |
| A* | Lowest evaluation value | Priority queue | Yes, with the consistent heuristics used here and no cutoff |

A* selects the next node using:

$$
f(n) = g(n) + h(n)
$$

- $g(n)$: actual path cost from the initial state.
- $h(n)$: estimated remaining cost.
- $f(n)$: estimated total solution cost through the node.

Insertion order resolves equal priorities. A* tracks the lowest discovered path cost and expanded states; depth-limited DFS tracks the best discovered depth so a shorter arrival can be explored again.

<details>
<summary><strong>View A* algorithm flowchart</strong></summary>

<p align="center">
  <img src="docs/figures/astar_flowchart.png" width="570" alt="A* graph search algorithm flowchart">
</p>
</details>

### Heuristic Functions

| Heuristic | Description |
|---|---|
| Zero | Provides no estimate of remaining cost, serving as an uninformed control. |
| Misplaced Tiles | Counts numbered tiles outside their goal positions. |
| Manhattan Distance | Sums the horizontal and vertical distances of numbered tiles from their goal positions. |
| Linear Conflict | Strengthens Manhattan distance by accounting for conflicting tile order within goal rows and columns. |

All four ignore the blank when calculating tile distances or positions.

<p align="center">
  <img src="docs/figures/heuristic_comparison.png" width="740" alt="Initial and goal configurations of the T4 heuristic worked example">
</p>

For T4, Misplaced Tiles = 7 and Manhattan Distance = 8, compared with an optimal solution cost of 8.

## Performance Evaluation

Six search variants were evaluated across eight configurations ranging from already solved to the hardest possible optimal depth, including one unsolvable input. Each combination was measured five times with identical experiment limits.

### Hardest benchmark (T7, optimal depth 31)

| Algorithm | Solution cost | Expanded nodes | Median time (ms) | Peak frontier |
|---|---:|---:|---:|---:|
| BFS | 31 | 181,438 | 346.29 | 25,134 |
| Depth-limited DFS | — | 200,000 | 489.37 | 29 |
| A* – Zero | 31 | 181,438 | 517.42 | 25,134 |
| A* – Misplaced Tiles | 31 | 143,839 | 527.79 | 24,625 |
| A* – Manhattan | 31 | 20,290 | **91.15** | 9,310 |
| A* – Linear Conflict | 31 | **12,486** | 126.84 | 6,283 |

Depth-limited DFS reached the expansion limit on T7. The timing values are measured results, not hardware-independent guarantees. Peak frontier is a count of pending nodes rather than total memory consumption.

<p align="center">
  <img src="results/plots/expanded.png" width="760" alt="Expanded nodes versus optimal solution depth">
</p>
<p align="center">
  <img src="results/plots/median_ms.png" width="760" alt="Median execution time versus optimal solution depth">
</p>

**Key findings**

- Linear Conflict reduced node expansions by 93.12% compared with BFS on T7.
- Manhattan distance was the fastest of the tested variants on T7, balancing heuristic computation cost and search efficiency.
- A* with Zero expanded the same number of nodes as BFS, but priority-queue overhead increased its execution time on T7.
- Depth-limited DFS solved 4 of 7 solvable configurations within the 200,000-expansion limit, with only one optimal solution.

Further plots and raw experimental data are available in [results/](results/).

## Repository Structure

```text
8-Puzzle-AI-Solver/
├── src/
│   ├── main.py
│   ├── puzzle.py
│   ├── algorithms.py
│   ├── heuristics.py
│   ├── search.py
│   ├── benchmark.py
│   └── visualisation.py
├── tests/
│   └── test_puzzle.py
├── demo/
│   ├── index.html
│   └── streamlit_app.py
├── results/
│   ├── benchmark_results.csv
│   ├── raw_trials.csv
│   ├── depth_limit_results.csv
│   ├── depth_limit_raw.csv
│   ├── environment.txt
│   └── plots/
├── docs/
│   ├── Technical_Report.pdf
│   └── figures/
├── assets/
│   ├── demo_preview.png
│   └── demo.gif
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation & Usage

Use Python 3.9 or later. Run the commands below from the root of the downloaded or cloned repository.

```bash
python3 -m pip install -r requirements.txt
```

### Interactive terminal menu

```bash
python3 src/main.py
```

### Solve a benchmark configuration

```bash
python3 src/main.py --case T4 --algorithm astar_manhattan
```

### Solve a custom puzzle

```bash
python3 src/main.py --state 1 3 6 5 0 2 4 7 8 --algorithm astar_linear
```

Use zero for the blank. The algorithm identifiers are:

```text
bfs
dfs
astar_zero
astar_misplaced
astar_manhattan
astar_linear
```

### Browser demonstration

Open `demo/index.html` in a modern browser. Select a benchmark and algorithm, solve the puzzle, then play or step through the solution. The standalone HTML demonstration uses a JavaScript implementation of the search algorithms; the Python benchmarks are separate.

## Reproducing the Experiments

Run all benchmarks with five trials per configuration and algorithm:

```bash
python3 src/benchmark.py --repeats 5 --output rerun_results
```

Run the DFS depth-limit study:

```bash
python3 src/benchmark.py --depth-study --repeats 5 --output rerun_results
```

The separate output directory preserves the original committed results. Use the interactive menu's graph and solution-path options to generate visualisations. The default menu reads from and writes to the project results directory.

**Experiment settings:** unit step cost, Up/Down/Left/Right action order, DFS depth limit of 31, maximum 200,000 node expansions and insertion-order tie-breaking for A*.

## Testing

Run automated tests from the project root:

```bash
python3 -m unittest discover -s tests -v
```

The tests cover state validation, inversion parity, legal moves, heuristic properties and search correctness.

## Limitations & Future Work

- The current implementation is restricted to the 3 × 3 puzzle.
- A single benchmark at each selected depth cannot represent every possible configuration.
- Peak frontier size does not measure total process memory.
- The expansion cutoff can prevent DFS from finding a solution, even for solvable states.

Possible extensions include IDA*, pattern database heuristics, larger puzzles and direct memory profiling.

## Technical Report

The [technical report](docs/Technical_Report.pdf) describes the problem formalisation, environment design, search algorithms, implementation, experimental results, logical reasoning and critical evaluation.

## Author

**Akira A. C. Fukutomi**  
[GitHub](https://github.com/Akira5298) · [Portfolio](https://akirafukutomi.com)
