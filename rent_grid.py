import math

import numpy as np

from manimlib import *


GRID_SIZE = 7.2
GRID_DIMENSION = 10
DECAY_LENGTH = 2.2
ARTIFICIAL_CENTROID_WEIGHT = 0.75
MAX_RENT = 100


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

    if abs(cross_sum) < 1e-12:
        raise ValueError("The polygon must have non-zero area")
    return np.array([
        weighted_x / (3 * cross_sum),
        weighted_y / (3 * cross_sum),
        0,
    ])


def distance_decay(distance):
    return math.exp(-distance / DECAY_LENGTH)


def generate_rent_values():
    """Return {(row, column): rent}, using 1-based grid coordinates."""
    half_size = GRID_SIZE / 2
    pitch = GRID_SIZE / GRID_DIMENSION
    centroid = polygon_centroid([
        (-half_size, -half_size),
        (half_size, -half_size),
        (half_size, half_size),
        (-half_size, half_size),
    ])
    artificial_centroid = np.array([2.7, 2.7, 0])

    scores = {}
    for row in range(GRID_DIMENSION):
        y = half_size - (row + 0.5) * pitch
        for column in range(GRID_DIMENSION):
            x = -half_size + (column + 0.5) * pitch
            cell_center = np.array([x, y])

            centroid_decay = distance_decay(
                np.linalg.norm(cell_center - centroid[:2])
            )
            artificial_decay = distance_decay(
                np.linalg.norm(cell_center - artificial_centroid[:2])
            )
            score = (
                centroid_decay
                + ARTIFICIAL_CENTROID_WEIGHT * artificial_decay
            ) / (1 + ARTIFICIAL_CENTROID_WEIGHT)
            scores[(row + 1, column + 1)] = score

    multiplication_factor = MAX_RENT / max(scores.values())
    return {
        cell: score * multiplication_factor
        for cell, score in scores.items()
    }


class RentGrid(Scene):
    """Display rent values from a two-centroid, 10-by-10 grid."""

    def construct(self):
        self.rent_values = generate_rent_values()
        pitch = GRID_SIZE / GRID_DIMENSION

        min_rent = min(self.rent_values.values())
        max_rent = max(self.rent_values.values())
        squares = VGroup()
        labels = VGroup()

        for (row, column), rent in self.rent_values.items():
            x = -GRID_SIZE / 2 + (column - 0.5) * pitch
            y = GRID_SIZE / 2 - (row - 0.5) * pitch
            color_strength = (rent - min_rent) / (max_rent - min_rent)

            square = Square(side_length=pitch * 0.94)
            square.move_to([x, y, 0])
            square.set_fill(
                interpolate_color(BLUE_E, RED, color_strength),
                opacity=0.95,
            )
            square.set_stroke(WHITE, width=0.8)
            squares.add(square)

            label = Text(f"${rent:.1f}", font_size=16, color=WHITE)
            label.move_to([x, y, 0])
            labels.add(label)

        geometric_centroid = np.array([0, 0, 0])
        artificial_centroid = np.array([2.7, 2.7, 0])
        self.add(
            squares,
            labels,
            Dot(geometric_centroid, radius=0.045, color=WHITE),
            Dot(artificial_centroid, radius=0.055, color=YELLOW),
        )
        self.wait()
