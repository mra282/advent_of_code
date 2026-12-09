from pathlib import Path

SHAPES: dict[str, frozenset[str]] = {
    "|": frozenset({"N", "S"}),
    "-": frozenset({"E", "W"}),
    "F": frozenset({"S", "E"}),
    "7": frozenset({"S", "W"}),
    "L": frozenset({"N", "E"}),
    "J": frozenset({"N", "W"}),
}

BASE_TIME: dict[str, int] = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}

DIRS: dict[str, tuple[int, int, str]] = {
    "N": (-1, 0, "S"),
    "S": (1, 0, "N"),
    "E": (0, 1, "W"),
    "W": (0, -1, "E"),
}


def read_input(file_path: str | Path) -> list[list[str]]:
    if not Path(file_path).exists():
        raise FileNotFoundError("input file not found")
    with open(file_path, "r") as f:
        lines = [list(line.strip()) for line in f if line.strip()]
    if not lines:
        raise ValueError("input file is empty")
    return lines


def get_candidates(board: list[list[str]], r: int, c: int) -> list[str]:
    rows, cols = len(board), len(board[0])
    required: set[str] = set()
    forbidden: set[str] = set()

    for d, (dr, dc, opp) in DIRS.items():
        nr, nc = r + dr, c + dc
        if not (0 <= nr < rows and 0 <= nc < cols):
            forbidden.add(d)
        else:
            neighbor = board[nr][nc]
            if neighbor == "#":
                forbidden.add(d)
            elif neighbor in SHAPES:
                if opp in SHAPES[neighbor]:
                    required.add(d)
                else:
                    forbidden.add(d)

    return [
        sym
        for sym, dirs in SHAPES.items()
        if required <= dirs and dirs.isdisjoint(forbidden)
    ]


def check_parity_and_propagate(
    board: list[list[str]], total_traces: int
) -> list[list[str]] | None:
    rows, cols = len(board), len(board[0])
    grid = [row[:] for row in board]

    changed = True
    while changed:
        changed = False
        for r in range(rows):
            for c in range(cols):
                if grid[r][c] != ".":
                    continue
                cands = get_candidates(grid, r, c)
                if not cands:
                    return None
                if len(cands) == 1:
                    grid[r][c] = cands[0]
                    changed = True

        for r in range(rows - 1):
            known_crossings = 0
            unknown_cells: list[tuple[int, int]] = []
            for c in range(cols):
                top = grid[r][c]
                bot = grid[r + 1][c]
                if top == "#" or bot == "#":
                    continue
                if top in SHAPES:
                    if "S" in SHAPES[top]:
                        known_crossings += 1
                elif bot in SHAPES:
                    if "N" in SHAPES[bot]:
                        known_crossings += 1
                else:
                    unknown_cells.append((r, c))

            if not unknown_cells and (known_crossings % 2 != 0):
                return None
            if len(unknown_cells) == 1:
                ur, uc = unknown_cells[0]
                need_south = known_crossings % 2 == 1
                cands = [
                    sym
                    for sym in get_candidates(grid, ur, uc)
                    if ("S" in SHAPES[sym]) == need_south
                ]
                if not cands:
                    return None
                if len(cands) == 1:
                    grid[ur][uc] = cands[0]
                    changed = True

        for c in range(cols - 1):
            known_crossings = 0
            unknown_cells = []
            for r in range(rows):
                left = grid[r][c]
                right = grid[r][c + 1]
                if left == "#" or right == "#":
                    continue
                if left in SHAPES:
                    if "E" in SHAPES[left]:
                        known_crossings += 1
                elif right in SHAPES:
                    if "W" in SHAPES[right]:
                        known_crossings += 1
                else:
                    unknown_cells.append((r, c))

            if not unknown_cells and (known_crossings % 2 != 0):
                return None
            if len(unknown_cells) == 1:
                ur, uc = unknown_cells[0]
                need_east = known_crossings % 2 == 1
                cands = [
                    sym
                    for sym in get_candidates(grid, ur, uc)
                    if ("E" in SHAPES[sym]) == need_east
                ]
                if not cands:
                    return None
                if len(cands) == 1:
                    grid[ur][uc] = cands[0]
                    changed = True

    visited: set[tuple[int, int]] = set()
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] not in SHAPES or (r, c) in visited:
                continue

            comp: set[tuple[int, int]] = {(r, c)}
            stack = [(r, c)]
            is_closed = True

            while stack:
                cr, cc = stack.pop()
                sym = grid[cr][cc]
                for d in SHAPES[sym]:
                    dr, dc, _ = DIRS[d]
                    nr, nc = cr + dr, cc + dc
                    if not (0 <= nr < rows and 0 <= nc < cols) or grid[nr][nc] == "#":
                        return None
                    if grid[nr][nc] == ".":
                        is_closed = False
                    elif (nr, nc) not in comp:
                        comp.add((nr, nc))
                        stack.append((nr, nc))

            visited.update(comp)
            if is_closed and len(comp) < total_traces:
                return None

    return grid


def solve_single_loop(grid: list[list[str]]) -> list[list[str]]:
    rows, cols = len(grid), len(grid[0])
    total_traces = sum(cell != "#" for row in grid for cell in row)

    def backtrack(board: list[list[str]]) -> list[list[str]] | None:
        reduced = check_parity_and_propagate(board, total_traces)
        if reduced is None:
            return None

        best_cell: tuple[int, int] | None = None
        best_cands: list[str] = []

        for r in range(rows):
            for c in range(cols):
                if reduced[r][c] == ".":
                    cands = get_candidates(reduced, r, c)
                    if not cands:
                        return None
                    if best_cell is None or len(cands) < len(best_cands):
                        best_cell = (r, c)
                        best_cands = cands
                        if len(best_cands) == 2:
                            break
            if best_cell is not None and len(best_cands) == 2:
                break

        if best_cell is None:
            return reduced

        r, c = best_cell
        for sym in best_cands:
            reduced[r][c] = sym
            res = backtrack(reduced)
            if res is not None:
                return res
            reduced[r][c] = "."

        return None

    solution = backtrack(grid)
    if solution is None:
        raise ValueError("no valid loop found")
    return solution


def calculate_print_time(board: list[list[str]]) -> int:
    total = 0
    for r, row in enumerate(board):
        for c, tile in enumerate(row):
            if tile in BASE_TIME:
                position_factor = 1 + r + 1000 * c
                total += BASE_TIME[tile] * position_factor
    return total


def solve(grid: list[list[str]]) -> int:
    solved = solve_single_loop(grid)
    return calculate_print_time(solved)


def main() -> None:
    input_file = Path(__file__).parent / "input.txt"
    grid = read_input(input_file)
    print(f"total print time: {solve(grid)}")


if __name__ == "__main__":
    main()