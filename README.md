# Maze-Generator-Solver



A Python-based Artificial Intelligence project that generates random mazes and visualizes how different search algorithms find a path from a starting point to a goal.

The application combines **Randomized Depth-First Search (DFS)** for maze generation with **A*, Breadth-First Search (BFS), and Depth-First Search (DFS)** for pathfinding. It provides an interactive graphical interface where users can watch the search process in action.

## Features

- **Random Maze Generation:** Generates different mazes using randomized Depth-First Search.
- **Multiple Pathfinding Algorithms:** Solve mazes using A*, BFS, or DFS.
- **Visual Search Animation:** Watch the algorithms explore the maze step by step.
- **Path Visualization:** Displays the final route from the starting point to the destination.
- **Performance Information:** Displays the number of explored cells and final path length.
- **Animation Speed Control:** Choose between Slow, Normal, and Fast.
- **Interactive GUI:** Generate new mazes, solve them, and clear previous search results.

## Algorithms Used

### 1. Randomized Depth-First Search (Maze Generation)

The maze is generated using a randomized DFS algorithm.

- Starts from an initial cell.
- Randomly selects an unvisited neighboring cell.
- Removes the wall between the current cell and selected neighbor.
- Uses backtracking when no unvisited neighbors remain.

This process creates a connected maze with different layouts each time.

### 2. Breadth-First Search (BFS)

BFS explores the maze level by level using a queue.

- Explores nearby cells before moving farther away.
- Guarantees the shortest path when all movements have equal costs.
- Uses a First-In, First-Out (FIFO) queue.

### 3. Depth-First Search (DFS)

DFS explores one direction as deeply as possible before backtracking.

- Uses a stack to manage unexplored cells.
- Demonstrates depth-based exploration.
- Does not guarantee the shortest path.

### 4. A* Search

A* is an informed search algorithm that uses a heuristic to guide its exploration.

It calculates:

`f(n) = g(n) + h(n)`

Where:
- `g(n)` = Cost from the starting point to the current cell.
- `h(n)` = Estimated cost from the current cell to the goal.
- `f(n)` = Estimated total cost of the path.

This project uses Manhattan Distance as its heuristic:

`h(n) = |x1 - x2| + |y1 - y2|`

With four-directional movement and equal movement costs, A* can find an optimal shortest path.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python 3 | Core programming language |
| Tkinter | Graphical user interface |
| Heapq | Priority queue for A* |
| Collections | Queue implementation for BFS |
| Random | Randomized maze generation |
| VS Code | Development environment |


## Installation and Setup

### Prerequisites

- Python 3.9 or newer
- Tkinter (usually included with Python)

### 1. Clone the Repository

```bash
git clone https://github.com/rehanahmaduk65-droid/maze-generator-and-solver.git
```

### 2. Navigate to the Project Directory

```bash
cd maze-generator-and-solver
```

### 3. Run the Application

```bash
python maze_generator_solver.py
```

On Windows, you can also use:

```bash
py maze_generator_solver.py
```

## How to Use

1. Run the Python application.
2. Click **Generate Maze** to create a new random maze.
3. Select a pathfinding algorithm: A*, BFS, or DFS.
4. Choose the animation speed.
5. Click **Solve Maze** to visualize the search process.
6. Observe the explored cells and final path.
7. Use **Clear Search** to remove the previous search visualization.

## Algorithm Comparison

| Algorithm | Data Structure | Shortest Path Guaranteed? |
|---|---|---|
| BFS | Queue | Yes, with equal movement costs |
| DFS | Stack | No |
| A* | Priority Queue | Yes, with an admissible heuristic |

## Current Limitations

- Uses a fixed maze grid size.
- Starting and goal positions are predefined.
- Movement is restricted to four directions.
- All movements have equal costs.
- Does not currently support manually placing obstacles or weighted terrain.

## Future Improvements

- Allow users to customize maze dimensions.
- Add manual placement of start and goal positions.
- Introduce weighted terrain and obstacle placement.
- Display execution time and memory usage.
- Add side-by-side algorithm comparisons.
- Implement pause and step-by-step controls.

## Contributors

**Rehan Ahmad**  

Developed as an Artificial Intelligence Mini GUI Project at **Manipal University Jaipur**, Department of Information Technology.
