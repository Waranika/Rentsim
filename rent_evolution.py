import os
import random
import sys

from manimlib import *


# ManimGL loads scene files directly, so add this folder for local imports.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from simulate_rents import run_simulation


class RentEvolution(Scene):
    """Animate rents and residents across ten years."""

    YEARS = 10

    def construct(self):
        # Keep the generated people and random tie-breaks consistent on reruns.
        random.seed(2026)
        simulation = run_simulation(iterations=self.YEARS)
        people = simulation["people"]
        history = simulation["history"]
        initial_rents = simulation["initial_rents"]

        grid_size = 6.2
        grid_dimension = 10
        pitch = grid_size / grid_dimension
        cell_size = pitch * 0.94
        all_prices = list(initial_rents.values())
        all_prices.extend(
            rent
            for round_data in history
            for rent in round_data["rents"].values()
        )
        min_rent = min(all_prices)
        max_rent = max(all_prices)

        title = Text("Housing Market Simulation", font_size=26)
        title.move_to([0, 3.72, 0])
        round_label = Text("Starting rents", font_size=18)
        round_label.move_to([0, 3.37, 0])
        status_label = Text("Residents shown as P001; Vac = vacant", font_size=14)
        status_label.move_to([0, -3.52, 0])
        self.add(title, round_label, status_label)

        squares = {}
        rent_labels = {}
        resident_labels = {}
        for row in range(grid_dimension):
            y = grid_size / 2 - (row + 0.5) * pitch
            for column in range(grid_dimension):
                cell = (row + 1, column + 1)
                x = -grid_size / 2 + (column + 0.5) * pitch
                rent = initial_rents[cell]
                color_strength = (rent - min_rent) / (max_rent - min_rent)

                square = Square(side_length=cell_size)
                square.move_to([x, y, 0])
                square.set_fill(
                    interpolate_color(BLUE_E, RED, color_strength),
                    opacity=0.95,
                )
                square.set_stroke(WHITE, width=0.8)
                squares[cell] = square

                rent_label = Text(f"${rent:.1f}", font_size=12, color=WHITE)
                rent_label.move_to([x, y + 0.10, 0])
                rent_labels[cell] = rent_label

                resident_label = Text("Vac", font_size=11, color=WHITE)
                resident_label.move_to([x, y - 0.12, 0])
                resident_labels[cell] = resident_label

        self.add(
            *squares.values(),
            *rent_labels.values(),
            *resident_labels.values(),
        )
        self.wait(0.5)

        for round_data in history:
            rents = round_data["rents"]
            winners = round_data["winners"]
            offers = round_data["offers"]
            animations = []

            for cell in initial_rents:
                row, column = cell
                x = -grid_size / 2 + (column - 0.5) * pitch
                y = grid_size / 2 - (row - 0.5) * pitch
                rent = rents[cell]
                color_strength = (rent - min_rent) / (max_rent - min_rent)

                new_square = Square(side_length=cell_size)
                new_square.move_to([x, y, 0])
                new_square.set_fill(
                    interpolate_color(BLUE_E, RED, color_strength),
                    opacity=0.95,
                )
                new_square.set_stroke(WHITE, width=0.8)
                animations.append(Transform(squares[cell], new_square))

                new_rent_label = Text(f"${rent:.1f}", font_size=12, color=WHITE)
                new_rent_label.move_to([x, y + 0.10, 0])
                animations.append(Transform(rent_labels[cell], new_rent_label))

                winner = winners.get(cell)
                resident = (
                    f"P{int(winner.split('_')[1]):03d}"
                    if winner is not None
                    else "Vac"
                )
                new_resident_label = Text(resident, font_size=11, color=WHITE)
                new_resident_label.move_to([x, y - 0.12, 0])
                animations.append(
                    Transform(resident_labels[cell], new_resident_label)
                )

            year = round_data["year"]
            round_target = Text(f"Year {year} / {self.YEARS}", font_size=18)
            round_target.move_to([0, 3.37, 0])
            animations.append(Transform(round_label, round_target))

            contested = sum(len(bidders) > 1 for bidders in offers.values())
            offer_count = sum(len(bidders) for bidders in offers.values())
            status_target = Text(
                f"Pop: {round_data['population']} "
                f"(+{len(round_data['births'])}, -{len(round_data['deaths'])})"
                f" | Offers: {offer_count} | Assigned: {len(winners)}"
                f" | Contested houses: {contested}",
                font_size=14,
            )
            status_target.move_to([0, -3.52, 0])
            animations.append(Transform(status_label, status_target))

            self.play(*animations, run_time=0.5)
            self.wait(0.35)
