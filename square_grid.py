import math

import numpy as np

from manimlib import *


def polygon_centroid(vertices):
    """Return a polygon's area centroid using the shoelace formula."""
    cross_sum = 0
    weighted_x = 0
    weighted_y = 0
    for (x1, y1), (x2, y2) in zip(vertices, vertices[1:] + vertices[:1]):
        cross = x1 * y2 - x2 * y1
        cross_sum += cross
        weighted_x += (x1 + x2) * cross
        weighted_y += (y1 + y2) * cross

    return np.array([
        weighted_x / (3 * cross_sum),
        weighted_y / (3 * cross_sum),
        0,
    ])


def distance_decay(distance, decay_length=2.2):
    return math.exp(-distance / decay_length)


def generate_attractivity_values(grid_size=7.2, grid_dimension=10):
    """Return each cell's two-centroid attractivity score, keyed by row/column."""
    half_size = grid_size / 2
    pitch = grid_size / grid_dimension
    centroid = polygon_centroid([
        (-half_size, -half_size),
        (half_size, -half_size),
        (half_size, half_size),
        (-half_size, half_size),
    ])
    artificial_centroid = np.array([2.7, 2.7, 0])

    values = {}
    for row in range(grid_dimension):
        y = half_size - (row + 0.5) * pitch
        for column in range(grid_dimension):
            x = -half_size + (column + 0.5) * pitch
            cell_center = np.array([x, y])
            centroid_decay = distance_decay(
                np.linalg.norm(cell_center - centroid[:2])
            )
            artificial_decay = distance_decay(
                np.linalg.norm(cell_center - artificial_centroid[:2])
            )
            values[(row + 1, column + 1)] = (
                centroid_decay + 0.75 * artificial_decay
            ) / 1.75
    return values


class SquareGrid10x10(Scene):
    """Display a 10-by-10 grid scored by two centroid distance decays."""

    def construct(self):
        grid_size = 7.2
        grid_dimension = 10
        pitch = grid_size / grid_dimension
        half_size = grid_size / 2

        centroid = polygon_centroid([
            (-half_size, -half_size),
            (half_size, -half_size),
            (half_size, half_size),
            (-half_size, half_size),
        ])
        artificial_centroid = np.array([2.7, 2.7, 0])

        values = generate_attractivity_values(grid_size, grid_dimension)
        cells = [
            (
                -half_size + (column - 0.5) * pitch,
                half_size - (row - 0.5) * pitch,
                value,
            )
            for (row, column), value in values.items()
        ]

        min_value = min(cell[2] for cell in cells)
        max_value = max(cell[2] for cell in cells)
        squares = VGroup()
        labels = VGroup()
        for x, y, value in cells:
            color_strength = (value - min_value) / (max_value - min_value)
            square = Square(side_length=pitch * 0.94)
            square.move_to([x, y, 0])
            square.set_fill(interpolate_color(BLUE_E, RED, color_strength), opacity=0.95)
            square.set_stroke(WHITE, width=0.8)
            squares.add(square)

            label = Text(f"{value:.2f}", font_size=18, color=WHITE)
            label.move_to([x, y, 0])
            labels.add(label)

        self.add(
            squares,
            labels,
            Dot(centroid, radius=0.045, color=WHITE),
            Dot(artificial_centroid, radius=0.055, color=YELLOW),
        )
        self.wait()
