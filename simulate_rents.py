import math
import random

from generate_people import generate_people
from rent_grid import generate_rent_values
from square_grid import generate_attractivity_values


ITERATIONS = 10
RENT_INCREASE_PER_OFFER = 0.01
NO_OFFER_RENT_FACTOR = 0.99


def run_simulation(iterations=ITERATIONS):
    """Run repeated one-choice housing rounds and return the full history."""
    people = generate_people()
    rents = generate_rent_values()
    initial_rents = rents.copy()
    attractivity = generate_attractivity_values()
    cells = list(rents)
    history = []

    for iteration in range(1, iterations + 1):
        rents_before_round = rents.copy()
        offers = {cell: [] for cell in cells}

        # Each person makes one offer to their highest-ratio affordable house.
        for person_id, person in people.items():
            budget = person["max_rent_budget"]
            affordable = [cell for cell in cells if rents[cell] <= budget]
            if not affordable:
                continue

            ratios = {
                cell: attractivity[cell] / rents[cell]
                for cell in affordable
            }
            best_ratio = max(ratios.values())
            tied_best = [
                cell
                for cell, ratio in ratios.items()
                if math.isclose(ratio, best_ratio, rel_tol=1e-9, abs_tol=1e-12)
            ]
            offers[random.choice(tied_best)].append(person_id)

        # Resolve each house's offers by max budget; randomly break budget ties.
        winners = {}
        for cell, bidders in offers.items():
            if not bidders:
                continue
            highest_budget = max(
                people[person_id]["max_rent_budget"]
                for person_id in bidders
            )
            tied_winners = [
                person_id
                for person_id in bidders
                if people[person_id]["max_rent_budget"] == highest_budget
            ]
            winners[cell] = random.choice(tied_winners)

        # Demand raises rent by 1% per offer; no offers lower rent by 1%.
        offers_per_cell = {cell: len(bidders) for cell, bidders in offers.items()}
        for cell, offer_count in offers_per_cell.items():
            if offer_count:
                rents[cell] *= 1 + RENT_INCREASE_PER_OFFER * offer_count
            else:
                rents[cell] *= NO_OFFER_RENT_FACTOR

        round_data = {
            "iteration": iteration,
            "offers": {cell: tuple(bidders) for cell, bidders in offers.items()},
            "winners": winners.copy(),
            "rents_before": rents_before_round,
            "rents": rents.copy(),
        }
        history.append(round_data)

        contested_houses = sum(count > 1 for count in offers_per_cell.values())
        print(
            f"Iteration {iteration:2}: "
            f"{len(winners):3} houses assigned, "
            f"{contested_houses:2} contested, "
            f"{sum(offer_count == 0 for offer_count in offers_per_cell.values()):2} "
            f"no-offer houses, "
            f"rent range ${min(rents.values()):.2f}-${max(rents.values()):.2f}"
        )

    return {
        "people": people,
        "attractivity": attractivity,
        "initial_rents": initial_rents,
        "history": history,
        "final_rents": rents,
    }


if __name__ == "__main__":
    simulation = run_simulation()
