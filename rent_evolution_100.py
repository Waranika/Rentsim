import os
import random
import sys

from manimlib import *


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from simulate_rents import run_simulation


class RentEvolution100(Scene):
    """Show a refreshed 10-by-10 housing grid for each of 100 years."""

    def construct(self):
        random.seed(2026)
        simulation = run_simulation(iterations=100)
        people = simulation["people"]
        history = simulation["history"]
        initial_rents = simulation["initial_rents"]

        snapshots = [("Initial", initial_rents, {}, 0, 0)]
        for year_data in history:
            offer_count = sum(len(bidders) for bidders in year_data["offers"].values())
            contested = sum(
                len(bidders) > 1 for bidders in year_data["offers"].values()
            )
            snapshots.append((
                f"Year {year_data['year']} / 100",
                year_data["rents"],
                year_data["winners"],
                offer_count,
                contested,
            ))

        all_prices = [
            rent
            for _, rents, _, _, _ in snapshots
            for rent in rents.values()
        ]
        min_rent = min(all_prices)
        max_rent = max(all_prices)

        grid_size = 6.2
        grid_dimension = 10
        pitch = grid_size / grid_dimension
        cell_size = pitch * 0.94

        for snapshot_index, (period, rents, winners, offers, contested) in enumerate(snapshots):
            self.clear()
            elements = []

            title = Text("Housing Market Simulation", font_size=26)
            title.move_to([0, 3.72, 0])
            period_label = Text(period, font_size=18)
            period_label.move_to([0, 3.37, 0])
            elements.extend([title, period_label])

            for row in range(grid_dimension):
                y = grid_size / 2 - (row + 0.5) * pitch
                for column in range(grid_dimension):
                    cell = (row + 1, column + 1)
                    x = -grid_size / 2 + (column + 0.5) * pitch
                    rent = rents[cell]
                    color_strength = (rent - min_rent) / (max_rent - min_rent)

                    square = Square(side_length=cell_size)
                    square.move_to([x, y, 0])
                    square.set_fill(
                        interpolate_color(BLUE_E, RED, color_strength),
                        opacity=0.95,
                    )
                    square.set_stroke(WHITE, width=0.8)
                    elements.append(square)

                    rent_label = Text(f"${rent:.1f}", font_size=12, color=WHITE)
                    rent_label.move_to([x, y + 0.10, 0])
                    elements.append(rent_label)

                    person_id = winners.get(cell)
                    resident = (
                        f"P{int(person_id.split('_')[1]):03d}"
                        if person_id is not None
                        else "Vac"
                    )
                    resident_label = Text(resident, font_size=11, color=WHITE)
                    resident_label.move_to([x, y - 0.12, 0])
                    elements.append(resident_label)

            if snapshot_index == 0:
                status_text = "Residents shown as P001; Vac = vacant"
            else:
                status_text = (
                    f"Pop: {history[snapshot_index - 1]['population']}"
                    f" (+{len(history[snapshot_index - 1]['births'])},"
                    f" -{len(history[snapshot_index - 1]['deaths'])})"
                    f" | Offers: {offers} | Assigned: {len(winners)}"
                    f" | Contested houses: {contested}"
                )
            status_label = Text(status_text, font_size=14)
            status_label.move_to([0, -3.52, 0])
            elements.append(status_label)
            self.add(*elements)

            # Rebuild each year's frame rather than retaining hundreds of
            # vector-text transform targets, keeping long renders memory-safe.
            self.wait(0.6 if snapshot_index == 0 or snapshot_index == 100 else 0.2)
