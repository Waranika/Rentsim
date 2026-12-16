import math
import os
import random
import sys

from manimlib import *


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from simulate_rents import run_simulation


class RentAverageGraph(Scene):
    """Plot average, highest, and lowest house rents over ten years."""

    YEARS = 10

    def construct(self):
        random.seed(2026)
        simulation = run_simulation(iterations=self.YEARS)

        rent_snapshots = [simulation["initial_rents"]]
        rent_snapshots.extend(
            round_data["rents"] for round_data in simulation["history"]
        )
        rounds = list(range(len(rent_snapshots)))
        averages = [
            sum(rents.values()) / len(rents)
            for rents in rent_snapshots
        ]
        highest = [max(rents.values()) for rents in rent_snapshots]
        lowest = [min(rents.values()) for rents in rent_snapshots]

        plot_left, plot_right = -5.2, 5.2
        plot_bottom, plot_top = -2.6, 2.45
        max_rent = max(highest)
        y_max = math.ceil(max_rent / 25) * 25 + 10

        def point_for(round_index, rent):
            x = (
                plot_left
                + (plot_right - plot_left) * round_index / self.YEARS
            )
            y = plot_bottom + (plot_top - plot_bottom) * rent / y_max
            return np.array([x, y, 0])

        title = Text("Rent Price by Year", font_size=30)
        title.move_to([0, 3.65, 0])
        self.add(title)

        # Legend
        legend_items = [
            (YELLOW, "Average"),
            (RED, "Highest"),
            (BLUE, "Lowest"),
        ]
        legend_x = -2.7
        for color, label_text in legend_items:
            sample = Line(
                [legend_x, 3.05, 0],
                [legend_x + 0.38, 3.05, 0],
                color=color,
                stroke_width=3,
            )
            label = Text(label_text, font_size=16, color=color)
            label.next_to(sample, RIGHT, buff=0.1)
            self.add(sample, label)
            legend_x += 2.3

        # Axes and horizontal guides.
        x_axis = Line(
            [plot_left, plot_bottom, 0],
            [plot_right, plot_bottom, 0],
            color=WHITE,
            stroke_width=2,
        )
        y_axis = Line(
            [plot_left, plot_bottom, 0],
            [plot_left, plot_top, 0],
            color=WHITE,
            stroke_width=2,
        )
        self.add(x_axis, y_axis)

        tick_step = 25
        for rent_tick in range(0, y_max + 1, tick_step):
            y = plot_bottom + (plot_top - plot_bottom) * rent_tick / y_max
            guide = Line(
                [plot_left, y, 0],
                [plot_right, y, 0],
                color=WHITE,
                stroke_width=0.6,
            )
            guide.set_opacity(0.22)
            tick_label = Text(f"${rent_tick}", font_size=13, color=WHITE)
            tick_label.move_to([plot_left - 0.38, y, 0])
            self.add(guide, tick_label)

        tick_interval = max(1, self.YEARS // 10)
        tick_rounds = list(range(0, self.YEARS + 1, tick_interval))
        if tick_rounds[-1] != self.YEARS:
            tick_rounds.append(self.YEARS)
        for round_index in tick_rounds:
            point = point_for(round_index, 0)
            tick = Line(
                [point[0], plot_bottom, 0],
                [point[0], plot_bottom - 0.08, 0],
                color=WHITE,
                stroke_width=1,
            )
            label = Text("Start" if round_index == 0 else str(round_index),
                         font_size=13, color=WHITE)
            label.move_to([point[0], plot_bottom - 0.25, 0])
            self.add(tick, label)

        x_label = Text("Year", font_size=16)
        x_label.move_to([0, -3.48, 0])
        y_label = Text("Rent ($)", font_size=16)
        y_label.rotate(90 * DEGREES)
        y_label.move_to([-6.45, 0, 0])
        self.add(x_label, y_label)

        series = [
            (averages, YELLOW),
            (highest, RED),
            (lowest, BLUE),
        ]
        for values, color in series:
            points = [
                point_for(round_index, value)
                for round_index, value in enumerate(values)
            ]
            line = VMobject()
            line.set_points_as_corners(points)
            line.set_stroke(color=color, width=3)
            self.add(line)
            self.add(*[
                Dot(
                    point,
                    radius=0.045,
                    fill_color=color,
                    stroke_color=color,
                )
                for point in points
            ])

        max_round = highest.index(max(highest))
        min_round = lowest.index(min(lowest))
        max_round_label = "initial" if max_round == 0 else f"year {max_round}"
        min_round_label = "initial" if min_round == 0 else f"year {min_round}"

        max_point = point_for(max_round, highest[max_round])
        max_annotation = Text(
            f"Max ${highest[max_round]:.2f} ({max_round_label})",
            font_size=14,
            color=RED,
        )
        max_annotation.next_to(max_point, UP + LEFT, buff=0.08)
        self.add(max_annotation)

        min_point = point_for(min_round, lowest[min_round])
        min_annotation = Text(
            f"Min ${lowest[min_round]:.2f} ({min_round_label})",
            font_size=14,
            color=BLUE,
        )
        min_annotation.next_to(min_point, RIGHT + UP, buff=0.08)
        self.add(min_annotation)

        self.wait()
