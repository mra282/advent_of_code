package main

import (
	"fmt"
	"math/big"
	"os"
	"strings"
)

func main() {
	input, err := os.ReadFile("input.txt")
	if err != nil {
		fmt.Println(err)
		return
	}

	buttons := strings.Fields(string(input))
	available_numbers := map[string]bool{"0": true}
	pending_numbers := []string{"0"}

	for len(pending_numbers) > 0 {
		value := pending_numbers[0]
		pending_numbers = pending_numbers[1:]

		for _, button := range buttons {
			next_value := press(value, button)
			if !available_numbers[next_value] {
				available_numbers[next_value] = true
				pending_numbers = append(pending_numbers, next_value)
			}
		}
	}

	total := new(big.Int)
	for number_text := range available_numbers {
		number, _ := new(big.Int).SetString(number_text, 10)
		total.Add(total, number)
	}
	fmt.Printf("sum = %s\n", total.String())
}

func press(value string, button string) string {
	command := button[1 : len(button)-1]
	result := ""

	if command == "oct" {
		number, _ := new(big.Int).SetString(value, 10)
		result = number.Text(8)
	} else if command == "bksp" {
		if len(value) == 1 {
			result = "0"
		} else {
			result = normalizeValue(value[:len(value)-1])
		}
	} else if command[0] == '*' {
		factor, _ := new(big.Int).SetString(command[1:], 10)
		number, _ := new(big.Int).SetString(value, 10)
		result = number.Mul(number, factor).String()
	} else if command[0] == '/' {
		divisor, _ := new(big.Int).SetString(command[1:], 10)
		number, _ := new(big.Int).SetString(value, 10)
		result = number.Quo(number, divisor).String()
	} else if strings.Contains(command, "->") {
		parts := strings.Split(command, "->")
		result = normalizeValue(strings.ReplaceAll(value, parts[0], parts[1]))
	} else if value == "0" {
		result = normalizeValue(command)
	} else {
		result = value + command
	}

	result = normalizeValue(result)
	if len(result) > 4 {
		return value
	}
	return result
}

func normalizeValue(value string) string {
	value = strings.TrimLeft(value, "0")
	if value == "" {
		return "0"
	}
	return value
}
