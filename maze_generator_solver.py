"""
AI Mini GUI Project: Maze Generator and Solver
Algorithm: Randomized DFS maze generation + A* / BFS / DFS pathfinding
Requirements: Python 3.x (Tkinter is included with most Python installations)
Run: python maze_generator_solver.py
"""

import tkinter as tk
from tkinter import ttk, messagebox
import random
import heapq
from collections import deque

ROWS = 21
COLS = 31
CELL_SIZE = 24
ANIMATION_DELAY = 18

WALL = 1
OPEN = 0


class MazeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Maze Generator & AI Solver")
        self.root.minsize(780, 650)
        self.root.configure(bg="#101827")

        self.rows = ROWS
        self.cols = COLS
        self.cell_size = CELL_SIZE
        self.maze = []
        self.start = (1, 1)
        self.goal = (self.rows - 2, self.cols - 2)
        self.visited = set()
        self.path = []
        self.search_seen = set()
        self.animation_job = None
        self.animation_steps = []
        self.animation_index = 0
        self.is_animating = False

        self._build_ui()
        self.generate_maze()

    def _build_ui(self):
        header = tk.Frame(self.root, bg="#101827")
        header.pack(fill="x", padx=18, pady=(16, 8))

        tk.Label(
            header, text="MAZE LAB", font=("Segoe UI", 23, "bold"),
            fg="#f4f7fb", bg="#101827"
        ).pack(anchor="w")
        tk.Label(
            header,
            text="Generate a maze, then watch an AI search for the shortest route.",
            font=("Segoe UI", 10), fg="#aab7ca", bg="#101827"
        ).pack(anchor="w", pady=(2, 0))

        controls = tk.Frame(self.root, bg="#1b2638", padx=12, pady=10)
        controls.pack(fill="x", padx=18, pady=(4, 10))

        self.generate_btn = self._button(controls, "Generate Maze", self.generate_maze)
        self.generate_btn.pack(side="left", padx=(0, 8), pady=3)

        self.solve_btn = self._button(controls, "Solve Maze", self.solve_maze, primary=True)
        self.solve_btn.pack(side="left", padx=(0, 8), pady=3)

        self.clear_btn = self._button(controls, "Clear Search", self.clear_search)
        self.clear_btn.pack(side="left", padx=(0, 12), pady=3)

        tk.Label(controls, text="Algorithm", fg="#dbe5f3", bg="#1b2638",
                 font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0, 6))
        self.algorithm = tk.StringVar(value="A*")
        self.algorithm_box = ttk.Combobox(
            controls, textvariable=self.algorithm, values=("A*", "BFS", "DFS"),
            state="readonly", width=7
        )
        self.algorithm_box.pack(side="left", padx=(0, 12), ipady=3)

        tk.Label(controls, text="Speed", fg="#dbe5f3", bg="#1b2638",
                 font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0, 6))
        self.speed = tk.StringVar(value="Normal")
        self.speed_box = ttk.Combobox(
            controls, textvariable=self.speed,
            values=("Slow", "Normal", "Fast"), state="readonly", width=8
        )
        self.speed_box.pack(side="left", ipady=3)

        self.canvas = tk.Canvas(
            self.root, bg="#0b1220", highlightthickness=1,
            highlightbackground="#34445c"
        )
        self.canvas.pack(fill="both", expand=True, padx=18, pady=(0, 10))
        self.canvas.bind("<Configure>", self._redraw)

        legend = tk.Frame(self.root, bg="#101827")
        legend.pack(fill="x", padx=22, pady=(0, 5))
        self._legend_item(legend, "#f4b942", "Start").pack(side="left", padx=(0, 16))
        self._legend_item(legend, "#f06464", "Goal").pack(side="left", padx=(0, 16))
        self._legend_item(legend, "#4f8cff", "Explored").pack(side="left", padx=(0, 16))
        self._legend_item(legend, "#44d7a8", "Final path").pack(side="left", padx=(0, 16))
        self._legend_item(legend, "#26364d", "Wall").pack(side="left", padx=(0, 16))

        self.status = tk.StringVar(value="Ready. Generate a maze or solve the current one.")
        status_bar = tk.Label(
            self.root, textvariable=self.status, anchor="w",
            fg="#dbe5f3", bg="#1b2638", font=("Segoe UI", 10), padx=12, pady=9
        )
        status_bar.pack(fill="x", padx=18, pady=(4, 16))

    def _button(self, parent, text, command, primary=False):
        bg = "#2f7df6" if primary else "#29384e"
        active = "#4a8dff" if primary else "#374a64"
        return tk.Button(
            parent, text=text, command=command, bg=bg, fg="white",
            activebackground=active, activeforeground="white",
            relief="flat", bd=0, padx=12, pady=7,
            font=("Segoe UI", 9, "bold"), cursor="hand2"
        )

    def _legend_item(self, parent, color, text):
        frame = tk.Frame(parent, bg="#101827")
        tk.Label(frame, text="  ", bg=color, width=2).pack(side="left", padx=(0, 5))
        tk.Label(frame, text=text, fg="#b8c5d8", bg="#101827",
                 font=("Segoe UI", 9)).pack(side="left")
        return frame

    def _cancel_animation(self):
        if self.animation_job is not None:
            try:
                self.root.after_cancel(self.animation_job)
            except tk.TclError:
                pass
        self.animation_job = None
        self.is_animating = False
        self.animation_steps = []
        self.animation_index = 0

    def generate_maze(self):
        self._cancel_animation()
        self.rows = max(9, int(self.rows) | 1)
        self.cols = max(9, int(self.cols) | 1)
        self.maze = [[WALL for _ in range(self.cols)] for _ in range(self.rows)]
        self.start = (1, 1)
        self.goal = (self.rows - 2, self.cols - 2)
        self.visited = set()
        self.path = []
        self.search_seen = set()

        # Randomized depth-first search: carve passages two cells at a time.
        stack = [self.start]
        self.maze[self.start[0]][self.start[1]] = OPEN
        directions = [(-2, 0), (2, 0), (0, -2), (0, 2)]

        while stack:
            r, c = stack[-1]
            options = []
            random.shuffle(directions)
            for dr, dc in directions:
                nr, nc = r + dr, c + dc
                if 1 <= nr < self.rows - 1 and 1 <= nc < self.cols - 1:
                    if self.maze[nr][nc] == WALL:
                        options.append((nr, nc, dr, dc))
            if options:
                nr, nc, dr, dc = random.choice(options)
                self.maze[r + dr // 2][c + dc // 2] = OPEN
                self.maze[nr][nc] = OPEN
                stack.append((nr, nc))
            else:
                stack.pop()

        self.maze[self.goal[0]][self.goal[1]] = OPEN
        self.clear_search()
        self._redraw()
        self.status.set("New maze generated using randomized Depth-First Search (DFS).")

    def clear_search(self):
        self._cancel_animation()
        self.path = []
        self.search_seen = set()
        self.visited = set()
        self._redraw()
        self.status.set("Search cleared. Choose A*, BFS, or DFS, then press Solve Maze.")

    def _neighbors(self, node):
        r, c = node
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < self.rows and 0 <= nc < self.cols and self.maze[nr][nc] == OPEN:
                yield (nr, nc)

    @staticmethod
    def _heuristic(a, b):
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def _search(self, algorithm):
        start, goal = self.start, self.goal
        parent = {start: None}
        explored_order = []

        if algorithm == "BFS":
            frontier = deque([start])
            discovered = {start}
            while frontier:
                current = frontier.popleft()
                explored_order.append(current)
                if current == goal:
                    break
                for nxt in self._neighbors(current):
                    if nxt not in discovered:
                        discovered.add(nxt)
                        parent[nxt] = current
                        frontier.append(nxt)

        elif algorithm == "DFS":
            frontier = [start]
            discovered = {start}
            while frontier:
                current = frontier.pop()
                explored_order.append(current)
                if current == goal:
                    break
                for nxt in self._neighbors(current):
                    if nxt not in discovered:
                        discovered.add(nxt)
                        parent[nxt] = current
                        frontier.append(nxt)

        else:  # A* with Manhattan-distance heuristic
            counter = 0
            frontier = [(self._heuristic(start, goal), 0, counter, start)]
            g_score = {start: 0}
            closed = set()
            while frontier:
                _, cost, _, current = heapq.heappop(frontier)
                if current in closed:
                    continue
                closed.add(current)
                explored_order.append(current)
                if current == goal:
                    break
                for nxt in self._neighbors(current):
                    tentative = cost + 1
                    if tentative < g_score.get(nxt, float("inf")):
                        g_score[nxt] = tentative
                        parent[nxt] = current
                        counter += 1
                        priority = tentative + self._heuristic(nxt, goal)
                        heapq.heappush(frontier, (priority, tentative, counter, nxt))

        if goal not in parent:
            return explored_order, []

        route = []
        node = goal
        while node is not None:
            route.append(node)
            node = parent[node]
        route.reverse()
        return explored_order, route

    def solve_maze(self):
        if not self.maze:
            messagebox.showinfo("Maze", "Generate a maze first.")
            return
        self._cancel_animation()
        self.path = []
        self.search_seen = set()
        algorithm = self.algorithm.get()
        explored, route = self._search(algorithm)
        self.animation_steps = explored + [("PATH", cell) for cell in route]
        self.animation_index = 0
        self._final_explored_count = len(explored)
        self._final_path_length = max(0, len(route) - 1)
        self._final_route_exists = bool(route)
        self.is_animating = True
        self.status.set(f"{algorithm} is searching... {len(explored)} cells explored in the computed search.")
        self._animate_next()

    def _animate_next(self):
        if not self.is_animating:
            return
        if self.animation_index >= len(self.animation_steps):
            self.is_animating = False
            self.animation_job = None
            if self._final_route_exists:
                self.status.set(
                    f"Done — {self.algorithm.get()} explored {self._final_explored_count} cells; "
                    f"path length: {self._final_path_length} steps."
                )
            else:
                self.status.set("No route found. Generate another maze and try again.")
            self._redraw()
            return

        item = self.animation_steps[self.animation_index]
        if isinstance(item, tuple) and len(item) == 2 and item[0] == "PATH":
            self.path.append(item[1])
        else:
            self.search_seen.add(item)
        self.animation_index += 1
        self._redraw()

        delay = {"Slow": 65, "Normal": ANIMATION_DELAY, "Fast": 1}.get(self.speed.get(), ANIMATION_DELAY)
        self.animation_job = self.root.after(delay, self._animate_next)

    def _redraw(self, event=None):
        if not hasattr(self, "canvas") or not self.maze:
            return
        self.canvas.delete("all")
        width = max(1, self.canvas.winfo_width())
        height = max(1, self.canvas.winfo_height())
        cell = max(5, min((width - 24) // self.cols, (height - 24) // self.rows))
        total_w = cell * self.cols
        total_h = cell * self.rows
        x0 = (width - total_w) // 2
        y0 = (height - total_h) // 2

        for r in range(self.rows):
            for c in range(self.cols):
                x1, y1 = x0 + c * cell, y0 + r * cell
                x2, y2 = x1 + cell, y1 + cell
                pos = (r, c)
                if pos == self.start:
                    color = "#f4b942"
                elif pos == self.goal:
                    color = "#f06464"
                elif pos in self.path:
                    color = "#44d7a8"
                elif pos in self.search_seen:
                    color = "#4f8cff"
                elif self.maze[r][c] == WALL:
                    color = "#26364d"
                else:
                    color = "#eaf0f8"
                self.canvas.create_rectangle(
                    x1, y1, x2, y2, fill=color, outline="#152033", width=1
                )

        # Markers stay visually distinct.
        for pos, label, color in ((self.start, "S", "#172033"), (self.goal, "G", "#172033")):
            r, c = pos
            cx = x0 + c * cell + cell / 2
            cy = y0 + r * cell + cell / 2
            if cell >= 12:
                self.canvas.create_text(cx, cy, text=label, fill=color,
                                        font=("Segoe UI", max(7, cell // 2), "bold"))


def main():
    root = tk.Tk()
    try:
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "TCombobox", fieldbackground="#f4f7fb", background="#dce5f2",
            foreground="#101827", padding=4
        )
    except tk.TclError:
        pass
    MazeApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
