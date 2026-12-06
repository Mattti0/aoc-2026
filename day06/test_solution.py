"""Tests for the Day 06 Part One solution."""

from pathlib import Path
import random
import unittest

from . import solution


EXAMPLE_PART_1: int = 6
EXAMPLE_PART_2: tuple[int, int] = (12, 22)
EXAMPLE_PART_2_ANCHORS: dict[int, tuple[int, int]] = {
    1: (11, 20),
    2: (10, 22),
    3: (12, 20),
}

# The example drawing, using relative coordinates before any rotation or flip.
EXAMPLE_LAYOUT: dict[int, tuple[int, int]] = {
    4: (0, 0),
    9: (0, 1),
    2: (0, 2),
    1: (1, 0),
    6: (1, 1),
    5: (1, 2),
    3: (2, 0),
    8: (2, 1),
    7: (2, 2),
}

# The eight rotations and reflections of a square grid, as (a, b, c, d) where
# x = a * row + b * column and y = c * row + d * column.
TRANSFORMS: list[tuple[int, int, int, int]] = [
    (1, 0, 0, 1),
    (1, 0, 0, -1),
    (-1, 0, 0, 1),
    (-1, 0, 0, -1),
    (0, 1, 1, 0),
    (0, 1, -1, 0),
    (0, -1, 1, 0),
    (0, -1, -1, 0),
]


def apply_transform(
    transform: tuple[int, int, int, int], row: int, column: int
) -> tuple[int, int]:
    """Apply one square-grid symmetry to a relative coordinate."""
    a, b, c, d = transform
    return (a * row + b * column, c * row + d * column)


def make_grid(size: int, seed: int = 0) -> tuple[list[str], int, dict[int, tuple[int, int]]]:
    """Build a shuffled grid and return its lines, center ID, and true layout."""
    ids = list(range(1, size * size + 1))
    random.Random(seed).shuffle(ids)
    grid = {
        (row, column): ids[row * size + column]
        for row in range(size)
        for column in range(size)
    }

    lines: list[str] = []
    for (row, column), node in grid.items():
        neighbors = []
        if row + 1 < size:
            neighbors.append(grid[(row + 1, column)])
        if column + 1 < size:
            neighbors.append(grid[(row, column + 1)])
        if neighbors:
            lines.append(f"{node}-" + ",".join(map(str, neighbors)))

    center = grid[(size // 2, size // 2)]
    layout = {node: position for position, node in grid.items()}
    return lines, center, layout


def grid_edges(lines: list[str]) -> list[tuple[int, int]]:
    """Return each edge represented by a grid's one-directional input lines."""
    edges = []
    for line in lines:
        node, neighbors = line.split("-", maxsplit=1)
        edges.extend((int(node), int(neighbor)) for neighbor in neighbors.split(","))
    return edges


class ExampleTests(unittest.TestCase):
    def test_part1_example(self) -> None:
        example_path = Path(__file__).with_name("example.txt")
        data = solution.parse_input(example_path.read_text(encoding="utf-8"))
        self.assertEqual(solution.solve_part1(data), EXAMPLE_PART_1)


class ParseGraphTests(unittest.TestCase):
    def test_includes_neighbor_only_nodes_and_all_example_ids(self) -> None:
        example_path = Path(__file__).with_name("example.txt")
        example_data = solution.parse_input(example_path.read_text(encoding="utf-8"))
        graph = solution.parse_graph(example_data)
        self.assertTrue(set(range(1, 10)).issubset(graph))

        graph = solution.parse_graph(["10-11"])
        self.assertEqual(set(graph), {10, 11})

    def test_edges_are_undirected_and_duplicates_are_removed(self) -> None:
        graph = solution.parse_graph(["1-2,3", "2-1", "3-1,2", "1-2"])
        self.assertEqual(
            graph,
            {
                1: {2, 3},
                2: {1, 3},
                3: {1, 2},
            },
        )

    def test_handles_whitespace_crlf_blank_lines_and_multi_digit_ids(self) -> None:
        graph = solution.parse_graph(
            [" 12 - 13 , 14\r", "", "14 - 15\r\n", "\t15 - 12 \t"]
        )
        self.assertEqual(
            graph,
            {
                12: {13, 14, 15},
                13: {12},
                14: {12, 15},
                15: {14, 12},
            },
        )

    def test_rejects_self_loop_lines(self) -> None:
        with self.assertRaises(ValueError):
            solution.parse_graph(["3-3"])

    def test_empty_input_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            solution.parse_graph([])
        with self.assertRaises(ValueError):
            solution.solve_part1([])


class FindMiddleLightTests(unittest.TestCase):
    def test_single_node_graph_returns_that_node(self) -> None:
        self.assertEqual(solution.find_middle_light({42: set()}), 42)


class SolvePartOneTests(unittest.TestCase):
    def test_synthetic_three_by_three_grid_has_known_center(self) -> None:
        # A known-answer synthetic fixture, independent of the shuffled-grid cases.
        data = [
            "8-4,2",
            "2-5,6",
            "6-1",
            "4-7,5",
            "5-3,1",
            "1-9",
            "7-3",
            "3-9",
            "9-1,3",
        ]
        self.assertEqual(solution.solve_part1(data), 5)

    def test_shuffled_odd_grids_return_geometric_center_id(self) -> None:
        for size in (3, 5, 7):
            with self.subTest(size=size):
                data, expected_center, _ = make_grid(size, seed=size * 19)
                self.assertEqual(solution.solve_part1(data), expected_center)

    def test_duplicate_and_reversed_edges_do_not_change_center(self) -> None:
        data, expected_center, _ = make_grid(5, seed=95)
        reversed_edges = [f"{right}-{left}" for left, right in grid_edges(data)]
        augmented_data = data + data + reversed_edges
        self.assertEqual(solution.solve_part1(data), expected_center)
        self.assertEqual(solution.solve_part1(augmented_data), expected_center)

    def test_even_sized_grids_have_no_unique_center(self) -> None:
        for size in (2, 4):
            with self.subTest(size=size):
                data, _, _ = make_grid(size, seed=size)
                with self.assertRaises(ValueError):
                    solution.solve_part1(data)

    def test_non_square_node_count_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            solution.solve_part1(["1-2", "2-3"])

    def test_disconnected_perfect_square_graph_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            solution.solve_part1(["1-2", "3-4"])


class BuildGridTests(unittest.TestCase):
    def test_single_node_is_placed_at_origin(self) -> None:
        self.assertEqual(solution.build_grid({42: set()}), {42: (0, 0)})

    def test_generated_square_grids_fill_the_plane_and_preserve_edges(self) -> None:
        for size in (2, 3, 5, 7):
            with self.subTest(size=size):
                data, _, _ = make_grid(size, seed=size * 7)
                graph = solution.parse_graph(data)
                layout = solution.build_grid(graph)

                self.assertEqual(len(layout), size * size)
                self.assertEqual(
                    set(layout.values()),
                    {(row, column) for row in range(size) for column in range(size)},
                )
                for node, neighbors in graph.items():
                    row, column = layout[node]
                    for neighbor in neighbors:
                        other_row, other_column = layout[neighbor]
                        self.assertEqual(
                            abs(row - other_row) + abs(column - other_column), 1
                        )

    def test_reconstructed_center_matches_part_one(self) -> None:
        for size in (3, 5, 7):
            with self.subTest(size=size):
                data, expected_center, _ = make_grid(size, seed=size * 19)
                layout = solution.build_grid(solution.parse_graph(data))
                by_position = {position: node for node, position in layout.items()}
                self.assertEqual(by_position[(size // 2, size // 2)], expected_center)

    def test_duplicate_and_reversed_edges_do_not_change_layout(self) -> None:
        data, _, _ = make_grid(5, seed=95)
        baseline = solution.build_grid(solution.parse_graph(data))
        reversed_edges = [f"{right}-{left}" for left, right in grid_edges(data)]
        augmented = solution.parse_graph(data + data + reversed_edges)
        self.assertEqual(solution.build_grid(augmented), baseline)

    def test_rejects_connected_graph_that_is_not_a_grid(self) -> None:
        with self.assertRaises(ValueError):
            solution.build_grid(solution.parse_graph(["1-2,3,4"]))
        # A 2x2 layout is square, but a path misses the fourth grid edge.
        with self.assertRaises(ValueError):
            solution.build_grid(solution.parse_graph(["1-2", "2-3", "3-4"]))

    def test_rejects_non_square_or_disconnected_graphs(self) -> None:
        with self.assertRaises(ValueError):
            solution.build_grid(solution.parse_graph(["1-2", "2-3"]))
        with self.assertRaises(ValueError):
            solution.build_grid(solution.parse_graph(["1-2", "3-4"]))


class OrientGridTests(unittest.TestCase):
    def test_example_anchors_place_every_light(self) -> None:
        placed = solution.orient_grid(EXAMPLE_LAYOUT, EXAMPLE_PART_2_ANCHORS)
        expected = {
            4: (10, 20),
            9: (10, 21),
            2: (10, 22),
            1: (11, 20),
            6: (11, 21),
            5: (11, 22),
            3: (12, 20),
            8: (12, 21),
            7: (12, 22),
        }
        self.assertEqual(placed, expected)
        self.assertEqual(placed[7], EXAMPLE_PART_2)

    def test_each_rotation_and_reflection_is_detected(self) -> None:
        for transform in TRANSFORMS:
            with self.subTest(transform=transform):
                anchors = {
                    node: apply_transform(transform, *EXAMPLE_LAYOUT[node])
                    for node in (1, 2, 3)
                }
                placed = solution.orient_grid(EXAMPLE_LAYOUT, anchors)
                expected = {
                    node: apply_transform(transform, *position)
                    for node, position in EXAMPLE_LAYOUT.items()
                }
                self.assertEqual(placed, expected)

    def test_rejects_inconsistent_or_incomplete_anchors(self) -> None:
        with self.assertRaises(ValueError):
            solution.orient_grid(EXAMPLE_LAYOUT, {1: (0, 0), 2: (1, 0), 3: (0, 1)})
        with self.assertRaises(ValueError):
            solution.orient_grid(EXAMPLE_LAYOUT, {1: (11, 20), 2: (10, 22)})
        with self.assertRaises(ValueError):
            solution.orient_grid(
                EXAMPLE_LAYOUT,
                {1: (11, 20), 2: (10, 22), 3: (12, 20), 99: (0, 0)},
            )


class SolvePartTwoTests(unittest.TestCase):
    def test_example_places_light_seven_at_12_22(self) -> None:
        example_path = Path(__file__).with_name("example.txt")
        data = solution.parse_input(example_path.read_text(encoding="utf-8"))
        self.assertEqual(
            solution.solve_part2(data, anchors=EXAMPLE_PART_2_ANCHORS, target=7),
            EXAMPLE_PART_2,
        )

    def test_generated_grid_with_known_orientation(self) -> None:
        data, _, layout = make_grid(5, seed=123)
        target = 17
        for transform in TRANSFORMS:
            with self.subTest(transform=transform):
                anchors = {
                    node: apply_transform(transform, *layout[node])
                    for node in (1, 2, 3)
                }
                expected = apply_transform(transform, *layout[target])
                self.assertEqual(
                    solution.solve_part2(data, anchors=anchors, target=target),
                    expected,
                )

    def test_unknown_target_is_rejected(self) -> None:
        data, _, _ = make_grid(5, seed=123)
        with self.assertRaises(ValueError):
            solution.solve_part2(data, anchors=EXAMPLE_PART_2_ANCHORS, target=999)


if __name__ == "__main__":
    unittest.main()
