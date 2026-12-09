from pathlib import Path


def read_input(file_path: str | Path) -> tuple[str, int, int]:
    lines = [line.strip() for line in Path(file_path).read_text().splitlines() if line.strip()]
    seed = lines[0].split(": ")[1]
    start = int(lines[1].split(": ")[1])
    length = int(lines[2].split(": ")[1])
    return seed, start, length


def solve_direct(seed: str, start: int, length: int) -> str:
    """Direct simulation — great when start + length is up to ~10^7."""
    buf = list(seed)
    target_len = start - 1 + length
    step = 1
    while len(buf) < target_len:
        chunk = buf[step - 1 : 2 * step - 1]
        buf.extend(reversed(chunk))
        step += 1
    return "".join(buf[start - 1 : start - 1 + length])


def solve_backtrack(seed: str, start: int, length: int) -> str:
    s_len = len(seed)

    def char_at(idx: int) -> str:
        # idx is 0-based
        while idx >= s_len:
            rem = idx - s_len
            n = int((1 + (1 + 8 * rem) ** 0.5) // 2)
            base_len = s_len + n * (n - 1) // 2
            offset = idx - base_len
            idx = (2 * n - 2) - offset
        return seed[idx]

    return "".join(char_at(start - 1 + i) for i in range(length))


def main() -> None:
    input_file = Path(__file__).parent / "input.txt"
    seed, start, length = read_input(input_file)

    start = start + 100000000000000
    print(solve_backtrack(seed, start, length))


if __name__ == "__main__":
    main()