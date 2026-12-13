import random
from pprint import pprint


def generate_people(count=100):
    """Return people keyed by ID, each with a random max rent budget."""
    return {
        f"person_{person_id:03d}": {
            "person": f"Person {person_id}",
            "max_rent_budget": random.randint(10, 100),
        }
        for person_id in range(1, count + 1)
    }


if __name__ == "__main__":
    people = generate_people()
    pprint(people)
