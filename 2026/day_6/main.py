from pathlib import Path
from collections import defaultdict
from typing import Optional


def get_input(file_path: Path) -> str:
    with open(file_path, "r") as f:
        return f.read().strip()


def parse_connections(lines: list[str]) -> dict[str, set[str]]:
    graph: dict[str, set[str]] = defaultdict(set)

    for raw_line in lines:
        line = raw_line.strip()
        if not line:
            continue

        node, neighbors_part = line.split("-", maxsplit=1)
        node = node.strip()
        graph[node]

        if neighbors_part.strip():
            for neighbor in neighbors_part.split(","):
                neighbor = neighbor.strip()
                if neighbor:
                    graph[node].add(neighbor)
                    graph[neighbor].add(node)

    return graph


def getDistances(graph: dict[str, set[str]], start: str) -> dict[str, int]:
    distances = {start: 0}
    queue = [start]
    for node in queue:
        for neighbor in graph[node]:
            if neighbor not in distances:
                distances[neighbor] = distances[node] + 1
                queue.append(neighbor)
    return distances


def find_center(graph: dict[str, set[str]]) -> str:
    center = ""
    shortest_max_distance = len(graph)

    for start in graph:
        max_distance = max(getDistances(graph, start).values())
        if max_distance < shortest_max_distance:
            center = start
            shortest_max_distance = max_distance

    return center


def orientGraph(
    graph: dict[str, set[str]],
    anchor_positions: dict[str, tuple[int, int]],
) -> dict[str, tuple[int, int]]:
    corners = [node for node, neighbors in graph.items() if len(neighbors) == 2]
    if len(corners) != 4 or any(anchor not in graph for anchor in anchor_positions):
        raise ValueError("expected a connected rectangular grid with four corners and valid anchors")

    corner_distances = {corner: getDistances(graph, corner) for corner in corners}
    if any(len(distances) != len(graph) for distances in corner_distances.values()):
        raise ValueError("graph must be connected")

    origin = corners[0]
    opposite = max(corners, key=lambda node: corner_distances[origin][node])
    adjacent = [corner for corner in corners if corner not in (origin, opposite)]
    x_corner, y_corner = adjacent
    x_distances = corner_distances[x_corner]
    y_distances = corner_distances[y_corner]
    width = corner_distances[origin][x_corner]
    height = corner_distances[origin][y_corner]

    raw_positions = {}
    for node in graph:
        origin_distance = corner_distances[origin][node]
        x = (origin_distance - x_distances[node] + width) // 2
        y = (origin_distance - y_distances[node] + height) // 2
        raw_positions[node] = (x, y)

    first_anchor = next(iter(anchor_positions))
    target_x, target_y = anchor_positions[first_anchor]

    for swap_axes in (False, True):
        for flip_x in (False, True):
            for flip_y in (False, True):
                max_x, max_y = (height, width) if swap_axes else (width, height)
                oriented_positions = {}
                for node, (x, y) in raw_positions.items():
                    if swap_axes:
                        x, y = y, x
                    if flip_x:
                        x = max_x - x
                    if flip_y:
                        y = max_y - y
                    oriented_positions[node] = (x, y)

                first_x, first_y = oriented_positions[first_anchor]
                offset_x = target_x - first_x
                offset_y = target_y - first_y
                if all(
                    (oriented_positions[anchor][0] + offset_x,
                     oriented_positions[anchor][1] + offset_y) == target
                    for anchor, target in anchor_positions.items()
                ):
                    return {
                        node: (x + offset_x, y + offset_y)
                        for node, (x, y) in oriented_positions.items()
                    }

    raise ValueError("anchor coordinates do not match this grid")

def location_point(positions: dict[str, tuple[int, int]], node: str) -> Optional[tuple[int, int]]:
    return positions.get(node)



def main():
    input_file = Path(__file__).parent / "input.txt"
    graph = parse_connections(get_input(input_file).splitlines())
    center = find_center(graph)
    positions = orientGraph(graph, {"1": (47, 30), "2": (29, 59), "3": (56, 35)})
    print(f"Center Point: {center}")
    print(f"Center Coordinates: {positions[center]}")

    node = "2026"
    point = location_point(positions, node)
    print(f"node coordinates: {point}")


if __name__ == "__main__":
    main()