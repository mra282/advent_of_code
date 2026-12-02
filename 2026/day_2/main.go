package main

import (
	"fmt"
	"os"
	"strings"
)

var waypoint_pattern = "roygbv"

func readFile(filename string) string {
	data, err := os.ReadFile(filename)
	if err != nil {
		fmt.Printf("Error reading file: %v\n", err)
		os.Exit(1)
	}
	return string(data)
}

func nextWaypoint(current_index int, target_waypoint string) int {
	target_waypoint_index := strings.Index(waypoint_pattern, target_waypoint)
	if target_waypoint_index == -1 {
		return -1
	}

	next_start := current_index + 1
	current_module := next_start % len(waypoint_pattern)

	distance := (target_waypoint_index - current_module + len(waypoint_pattern)) % len(waypoint_pattern)
	return next_start + distance
}

func sortList(waypointList []string) []string {
	sorted_list := make([]string, 0, len(waypointList))
	remaining := append([]string(nil), waypointList...)
	current_index := 0

	for len(remaining) > 0 {
		best_index := 0
		best_distance := -1

		for i, waypoint := range remaining {
			target_index := strings.Index(waypoint_pattern, waypoint)
			if target_index == -1 {
				continue
			}

			next_start := current_index + 1
			current_module := next_start % len(waypoint_pattern)
			distance := (target_index - current_module + len(waypoint_pattern)) % len(waypoint_pattern)

			if distance > best_distance {
				best_distance = distance
				best_index = i
			}
		}

		selected := remaining[best_index]
		sorted_list = append(sorted_list, selected)

		next_start := current_index + 1
		current_module := next_start % len(waypoint_pattern)
		target_index := strings.Index(waypoint_pattern, selected)
		distance := (target_index - current_module + len(waypoint_pattern)) % len(waypoint_pattern)
		current_index = next_start + distance

		remaining = append(remaining[:best_index], remaining[best_index+1:]...)
	}

	return sorted_list
}

func main() {
	current_index := 0
	waypoints := readFile("input.txt")
	waypoint_list := strings.Split(waypoints, "")
	fmt.Printf("Waypoints: %v\n", waypoint_list)
	waypoint_list = sortList(waypoint_list)
	fmt.Printf("Sorted waypoints: %v\n", waypoint_list)
	for _, waypoint := range waypoint_list {
		current_index = nextWaypoint(current_index, waypoint)
		if current_index == -1 {
			fmt.Printf("Invalid waypoint: %s\n", waypoint)
			return
		}
	}

	fmt.Printf("Final distance: %d\n", current_index)
}
