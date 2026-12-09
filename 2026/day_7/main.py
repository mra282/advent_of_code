from fractions import Fraction
from pathlib import Path
import re


def read_input(file_path: str | Path) -> list[str]:
    with open(file_path, "r") as f:
        return [line.strip() for line in f if line.strip()]


def parse_rules(lines: list[str]) -> dict[str, list[tuple]]:
    rules: dict[str, list[tuple]] = {}
    for line in lines:
        if m := re.fullmatch(r"([A-Z]+) is at (-?\d+),(-?\d+)", line):
            name, x, y = m.group(1), int(m.group(2)), int(m.group(3))
            rule = ("fixed", x, y)
        elif m := re.fullmatch(
            r"([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)", line
        ):
            name, dx, dy, src = (
                m.group(1),
                int(m.group(2)),
                int(m.group(3)),
                m.group(4),
            )
            rule = ("offset", src, dx, dy)
        elif m := re.fullmatch(
            r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)", line
        ):
            name, a, b = m.group(1), m.group(2), m.group(3)
            rule = ("between", a, b)
        else:
            raise ValueError(f"Unrecognized instruction: {line}")
        rules.setdefault(name, []).append(rule)
    return rules


def solve(lines: list[str], target: str = "SHOVEL") -> tuple[int, int]:
    rules = parse_rules(lines)
    names = set(rules)
    for node_rules in rules.values():
        for rule in node_rules:
            if rule[0] == "offset":
                names.add(rule[1])
            elif rule[0] == "between":
                names.update(rule[1:])
    if target not in names:
        raise KeyError(f"{target} missing")

    ordered_names = sorted(names)
    indices = {name: index for index, name in enumerate(ordered_names)}

    def solve_axis(axis: int) -> int:
        basis: dict[int, tuple[dict[int, Fraction], Fraction]] = {}

        for name, node_rules in rules.items():
            for rule in node_rules:
                kind = rule[0]
                if kind == "fixed":
                    terms = [(name, 1)]
                    value = rule[axis + 1]
                elif kind == "offset":
                    _, src, dx, dy = rule
                    terms = [(name, 1), (src, -1)]
                    value = (dx, dy)[axis]
                elif kind == "between":
                    _, a, b = rule
                    terms = [(name, 2), (a, -1), (b, -1)]
                    value = 0
                else:
                    raise ValueError(f"Unknown rule type: {kind}")

                coefficients: dict[int, Fraction] = {}
                for symbol, coefficient in terms:
                    index = indices[symbol]
                    coefficients[index] = (
                        coefficients.get(index, Fraction()) + coefficient
                    )
                row = {index: coeff for index, coeff in coefficients.items() if coeff}
                rhs = Fraction(value)

                while row:
                    pivot = min(row)
                    if pivot not in basis:
                        scale = row[pivot]
                        basis[pivot] = (
                            {index: coeff / scale for index, coeff in row.items()},
                            rhs / scale,
                        )
                        break

                    pivot_row, pivot_rhs = basis[pivot]
                    factor = row[pivot]
                    for index, coefficient in pivot_row.items():
                        reduced = row.get(index, Fraction()) - factor * coefficient
                        if reduced:
                            row[index] = reduced
                        else:
                            row.pop(index, None)
                    rhs -= factor * pivot_rhs
                else:
                    if rhs:
                        raise ValueError("Coordinate rules are inconsistent")

        for pivot in sorted(basis, reverse=True):
            row, rhs = basis[pivot]
            for index in sorted(
                (index for index in row if index != pivot and index in basis),
                reverse=True,
            ):
                factor = row[index]
                pivot_row, pivot_rhs = basis[index]
                for other_index, coefficient in pivot_row.items():
                    reduced = row.get(other_index, Fraction()) - factor * coefficient
                    if reduced:
                        row[other_index] = reduced
                    else:
                        row.pop(other_index, None)
                rhs -= factor * pivot_rhs
            basis[pivot] = row, rhs

        target_index = indices[target]
        if target_index not in basis or len(basis[target_index][0]) != 1:
            raise ValueError(f"Could not uniquely determine {target}")
        coordinate = basis[target_index][1]
        if coordinate.denominator != 1:
            raise ValueError(f"{target} has a non-integral coordinate: {coordinate}")
        return coordinate.numerator

    return solve_axis(0), solve_axis(1)


def main() -> None:
    input_file = Path(__file__).parent / "input.txt"
    lines = read_input(input_file)
    x, y = solve(lines, "X")
    print(f"{x},{y}")


if __name__ == "__main__":
    main()