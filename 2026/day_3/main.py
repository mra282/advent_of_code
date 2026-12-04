from pathlib import Path

TREE = "#"

def read_input(file_path: str | Path) -> list[str]:
    with open(file_path, "r") as f:
        return [line.strip() for line in f.readlines()]

def count_squares(rows: list[str]) -> int:
    cols_by_row: list[set[int]] = [
        {c for c, ch in enumerate(row) if ch == TREE}
        for row in rows
    ]

    num_rows = len(rows)
    total = 0

    for r1 in range(num_rows):
        cols1 = cols_by_row[r1]
        if len(cols1) < 2:
            continue

        for r2 in range(r1 + 1, num_rows):
            span = r2 - r1
            common_cols = cols1 & cols_by_row[r2]
            if len(common_cols) < 2:
                continue

            for c1 in common_cols:
                if (c1 + span) in common_cols:
                    total += 1

    return total

def count_rotated_squares(rows: list[str]) -> int:
    all_points: set[tuple[int, int]] = {
        (r, c)
        for r, row in enumerate(rows)
        for c, ch in enumerate(row)
        if ch == TREE
    }

    point_list = list(all_points)
    rotated_squares: set[frozenset[tuple[int, int]]] = set()

    for i, (r1, c1) in enumerate(point_list):
        for r2, c2 in point_list[i + 1 :]:
            dr = r2 - r1
            dc = c2 - c1

            # Skip axis-aligned segments (horizontal or vertical)
            if dr == 0 or dc == 0:
                continue

            p3 = (r1 - dc, c1 + dr)
            p4 = (r2 - dc, c2 + dr)

            if p3 in all_points and p4 in all_points:
                rotated_squares.add(frozenset({(r1, c1), (r2, c2), p3, p4}))

    return len(rotated_squares)
        

def main():
    input_path = Path(__file__).parent / "input.txt"
    grid = read_input(input_path)
    square_count = count_squares(grid)
    print(f"Number of squares: {square_count}")
    rotated_square_count = count_rotated_squares(grid)
    print(f"Number of rotated squares: {rotated_square_count}")
    print(f"Total squares: {square_count + rotated_square_count}")

if __name__ == "__main__":
    main()