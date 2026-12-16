from collections import deque
import math
import random

from generate_people import generate_person, generate_people
from rent_grid import generate_rent_values
from square_grid import generate_attractivity_values


ITERATIONS = 10
RENT_INCREASE_PER_OFFER = 0.01
NO_OFFER_RENT_FACTOR = 0.97


def run_simulation(iterations=ITERATIONS, birth_rate=0.02, death_rate=0.00785):
    """Run yearly preference-list housing rounds and return the full history."""
    people = generate_people()
    rents = generate_rent_values()
    initial_rents = rents.copy()
    attractivity = generate_attractivity_values()
    cells = list(rents)
    history = []
    next_person_number = len(people) + 1

    for iteration in range(1, iterations + 1):
        # Deaths happen first; survivors can have children, who join this
        # year's housing search. New households cannot die or give birth yet.
        deaths = []
        for person_id in tuple(people):
            if random.random() < death_rate:
                del people[person_id]
                deaths.append(person_id)

        births = []
        for _ in tuple(people):
            if random.random() < birth_rate:
                person_number = next_person_number
                next_person_number += 1
                person_id = f"person_{person_number:03d}"
                people[person_id] = generate_person(person_number)
                births.append(person_id)

        rents_before_round = rents.copy()
        offers = {cell: [] for cell in cells}
        preferences = {}

        # Rank affordable houses by attractivity/rent. Shuffle exact ties so
        # each person's preference order is random among equally good houses.
        for person_id, person in people.items():
            budget = person["max_rent_budget"]
            affordable = [cell for cell in cells if rents[cell] <= budget]
            ratios = {
                cell: attractivity[cell] / rents[cell]
                for cell in affordable
            }
            ranked = sorted(affordable, key=ratios.__getitem__, reverse=True)
            preference_order = []
            tie_group = []
            tie_ratio = None
            for cell in ranked:
                ratio = ratios[cell]
                if tie_group and not math.isclose(
                    ratio, tie_ratio, rel_tol=1e-9, abs_tol=1e-12
                ):
                    random.shuffle(tie_group)
                    preference_order.extend(tie_group)
                    tie_group = []
                if not tie_group:
                    tie_ratio = ratio
                tie_group.append(cell)
            if tie_group:
                random.shuffle(tie_group)
                preference_order.extend(tie_group)
            preferences[person_id] = preference_order

        # Deferred offers: rejected bidders continue down their preference
        # list. Each house holds the highest-budget offer it has received.
        next_choice = {person_id: 0 for person_id in people}
        winners = {}
        unassigned = deque(
            person_id
            for person_id in people
            if preferences[person_id]
        )
        while unassigned:
            person_id = unassigned.popleft()
            preference_index = next_choice[person_id]
            person_choices = preferences[person_id]
            if preference_index >= len(person_choices):
                continue

            cell = person_choices[preference_index]
            next_choice[person_id] += 1
            offers[cell].append(person_id)

            incumbent = winners.get(cell)
            if incumbent is None:
                winners[cell] = person_id
                continue

            new_budget = people[person_id]["max_rent_budget"]
            incumbent_budget = people[incumbent]["max_rent_budget"]
            new_wins = (
                new_budget > incumbent_budget
                or (
                    new_budget == incumbent_budget
                    and random.choice((True, False))
                )
            )
            if new_wins:
                winners[cell] = person_id
                unassigned.append(incumbent)
            else:
                unassigned.append(person_id)

        # Demand raises rent by 1% per offer; no offers lower rent by 3% yearly.
        offers_per_cell = {cell: len(bidders) for cell, bidders in offers.items()}
        for cell, offer_count in offers_per_cell.items():
            if offer_count:
                rents[cell] *= 1 + RENT_INCREASE_PER_OFFER * offer_count
            else:
                rents[cell] *= NO_OFFER_RENT_FACTOR

        round_data = {
            "iteration": iteration,
            "year": iteration,
            "births": tuple(births),
            "deaths": tuple(deaths),
            "population": len(people),
            "offers": {cell: tuple(bidders) for cell, bidders in offers.items()},
            "winners": winners.copy(),
            "rents_before": rents_before_round,
            "rents": rents.copy(),
        }
        history.append(round_data)

        contested_houses = sum(count > 1 for count in offers_per_cell.values())
        print(
            f"Year {iteration:2}: "
            f"population {len(people):3} (+{len(births):2}, -{len(deaths):2}), "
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
