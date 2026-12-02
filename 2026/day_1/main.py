from pathlib import Path
from collections import Counter


def product_of_three(numbers, frequency_function):
    counter = Counter(numbers)
    
    three_numbers = frequency_function(counter)    
    total_product = 1
    for num, count in three_numbers:
        total_product *= num
    
    return total_product

def read_input(path: Path) -> str:
    with open(path, "r") as f:
        return f.read()

def main():
    input_path = Path(__file__).parent / "input.txt"
    numbers = [int(line) for line in read_input(input_path).strip().splitlines()]

    most_common_product = product_of_three(numbers, lambda counter: counter.most_common(3))

    least_common_product = product_of_three(numbers, lambda counter: counter.most_common()[:-4:-1])

    print(f"most common product {most_common_product}")
    print(f"least common product {least_common_product}")
    

if __name__ == "__main__":
    main()