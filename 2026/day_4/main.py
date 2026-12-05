from pathlib import Path

def read_input(file_path: str | Path) -> list[str]:
    with open(file_path, "r") as f:
        # return [line.strip() for line in f.readlines()]
        return "".join(line.strip() for line in f.readlines()).split("\n\n")

def minimum_instructions(barcode: str) -> int:
    barcode_length = len(barcode)
    for L in range(1, barcode_length + 1):
        valid = True
        for S in range(L):
            known_characters = {barcode[i] for i in range(S, barcode_length, L) if barcode[i] != "?"}
            if len(known_characters) > 1:
                valid = False
                break
        if valid:
            return L
    return barcode_length

def main():
    total = 0
    input_file = Path(__file__).parent / "input.txt"
    barcodes = read_input(input_file)
    for barcode in barcodes:
        total += minimum_instructions(barcode)
    print(total)

if __name__ == "__main__":
    main()