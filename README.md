# Rentsim

Rentsim explores rent allocation on a 10×10 housing grid using ManimGL. It
includes two-centroid attractivity scores, household budgets and population
growth, yearly housing matching, rent updates, and rent/evolution graphs.

## Setup

Install the requirements in a Python environment:

```bash
python -m pip install -r requirements.txt
```

## Model

### Attractivity and initial rent

Each house has a fixed attractivity score based on exponential distance decay
from two points: the grid's geometric centroid and an artificial centroid at
`(2.7, 2.7)`. The geometric-centroid weight is `4/7`; the artificial-centroid
weight is `3/7` (a 25% reduction from its original equal weight). Initial
rents are scaled so the highest-priced house costs `$100`.

For house \(h\), a household ranks it using:

```text
attractivity[h] / current_rent[h]
```

It considers only houses whose rent is no greater than its maximum budget.

### Yearly matching

Each iteration represents one year. Households propose to affordable houses
in descending attractivity-to-rent order:

1. A house holds the proposal from the household with the highest maximum rent
   budget. Ties are resolved randomly.
2. A rejected or displaced household tries its next-best affordable house.
3. Matching continues until each household has a house or runs out of
   affordable choices. A house has at most one resident.

### Population and rent updates

- Each household has a 2% chance each year to produce one new household.
  New households receive a random maximum budget from `$10` to `$100` and
  participate in that same year's matching. They can produce households from
  the following year onward.
- Each household has a 0.00785 (0.785%) chance of dying each year. Deaths
  happen before births and matching; deceased households leave the population
  and their homes become available immediately. Newborn households cannot die
  or have children in their birth year.
- If a house receives `X` proposals during the year's matching, its rent is
  multiplied by `1 + 0.01 * X`. If it receives no proposals, its rent is
  multiplied by `0.97` (a 3% decrease).
- Simulation runs generate random budgets and tie-breaks. Manim scenes use a
  fixed seed to make their runs reproducible.

The initial rents are proportional to attractivity, so the initial
attractivity-to-rent ratios are equal (up to floating-point rounding). Yearly
rent changes cause these ratios to diverge.

## Run the simulations

Generate 100 households and their random budgets:

```bash
python generate_people.py
```

Run the 10-year simulation:

```bash
python simulate_rents.py
```

Run the 100-year version:

```bash
python simulate_rents_100.py
```

Each run prints yearly population, assignments, contested houses, no-offer
houses, and rent range.

## Rendered examples

### Grid visualizations

![10×10 two-centroid rent grid](output/rent_grid_two_centroids.png)

![France-shaped grid](output/france_10x10.png)

## Project evolution

Each stage below adds one feature to the model. Graphs show the average,
highest, and lowest rent across all 100 houses. All runs use the same fixed
seed (`2026`), so differences between stages come from the rule changes.
Graphs from earlier stages are kept in [`output/evolution/`](output/evolution/),
and their animations are linked at the commit that produced them.

### Stage 1: one offer per household

Commit [`fbc9d2c`](https://github.com/Waranika/Rentsim/commit/fbc9d2c)

- 100 households with random budgets from `$10` to `$100`.
- Each household makes **one** offer, to its best affordable
  attractivity-to-rent house. The highest budget wins; losers stay unhoused
  for that round.
- Rent rises by 1% per offer and falls by **1%** with no offers.
- 10 rounds.

**Result:** rents barely change. Each household makes only one offer, and
rents adjust by just 1% per offer or 1% with no offers. The average stays
near `$49` and the range stays near `$15`–`$100`.

![Stage 1 rent statistics](output/evolution/1_initial_rent_statistics.png)

[Stage 1 animation](https://github.com/Waranika/Rentsim/blob/fbc9d2c/output/RentEvolution_HD.mp4)

### Stage 2: rejected households try their next choice

Commit [`0f466d2`](https://github.com/Waranika/Rentsim/commit/0f466d2)

- Households rank every affordable house. A rejected or displaced household
  proposes to its next choice, which works like deferred acceptance. Each house
  holds the highest-budget offer it has received.
- Rent rules stay the same (+1% per offer, −1% with no offers).

**Result:** demand spreads over the whole grid, and rents rise quickly. The
lowest rent climbs from about `$15` to about `$73` in 10 rounds, and the average
goes from about `$49` to about `$86`.

![Stage 2 rent statistics](output/evolution/2_retry_bids_rent_statistics.png)

[Stage 2 animation](https://github.com/Waranika/Rentsim/blob/0f466d2/output/RentEvolution_HD.mp4)

### Stage 3: yearly steps, 3% vacancy decrease, and a 100-year run

Commit [`a81c926`](https://github.com/Waranika/Rentsim/commit/a81c926)

- Each iteration is now one **year**.
- A house with no offers now loses **3%** of its rent per year instead of 1%.
- Separate 100-year scripts were added (`simulate_rents_100.py`,
  `rent_evolution_100.py`, `rent_average_graph_100.py`). The 10-year versions
  still work.

![Stage 3 ten-year rent statistics](output/evolution/3_yearly_100_rent_statistics.png)

![Stage 3 100-year rent statistics](output/evolution/3_yearly_100_rent_statistics_100.png)

[Stage 3 ten-year animation](https://github.com/Waranika/Rentsim/blob/a81c926/output/RentEvolution_HD.mp4) ·
[Stage 3 100-year animation](https://github.com/Waranika/Rentsim/blob/a81c926/output/RentEvolution_100_720p.mp4)

**Result:** rents rise for about 10 years and then **plateau**. The average
stays near `$82`, the lowest rent near `$67`, and the highest near `$102`. After
that, roughly 48 houses are assigned each year and about 52 get no offers.

**Why it plateaus:** the rent rules push back against any change. Offers make
a house more expensive, which lowers its attractivity-to-rent ratio and can
push it over households' budgets. A house with no offers gets 3% cheaper each
year until it becomes attractive again. Rents settle where these increases
and decreases roughly cancel out. The fixed population with budgets capped at
`$100` also limits how high rents can go.

### Stage 4: population growth

Commit [`f4df04b`](https://github.com/Waranika/Rentsim/commit/f4df04b)

- Each household is a family unit. Every year, each one has a **2%** chance of
  producing one new household.
- A new household gets a random budget from `$10` to `$100`. It joins that
  same year's housing search and can produce households from the next year.

**Result:** the population grows from 100 to **665** households in 100 years,
but there are still only 100 houses. There is no longer a plateau: demand keeps
rising, so the average rent climbs past `$100` and the highest rent reaches
about `$126`. Because rents end up above most budgets, only **23** houses are
assigned in year 100.

![Stage 4 ten-year rent statistics](output/rent_statistics.png)

![Stage 4 100-year rent statistics](output/rent_statistics_100.png)

[Stage 4 ten-year animation](output/RentEvolution_HD.mp4) ·
[Stage 4 100-year animation](output/RentEvolution_100_720p.mp4)

The animations show each house's rent and resident (`Vac` means vacant), along
with the population and yearly matching counts.

![Year 100 housing state](output/rent_evolution_100_preview.png)

### Stage 5: household deaths

Each household now has a **0.785% annual death chance**, applied at the start
of each year, before births and housing matching. Deaths reduce the population
and release any occupied houses for that year's matching. The 2% birth chance
continues to apply to surviving households; births and deaths are displayed
separately in yearly simulation output.

**Result:** with the fixed seed, after 100 years the population is **298**
(334 births and 136 deaths), compared with 665 when deaths were not modeled.
In year 100, 28 of the 100 houses are assigned. Births still exceed deaths
overall, so the population continues to grow, but more slowly.

![Stage 5 ten-year rent statistics](output/rent_statistics.png)

![Stage 5 100-year rent statistics](output/rent_statistics_100.png)

[Stage 5 ten-year animation](output/RentEvolution_HD.mp4) ·
[Stage 5 100-year animation](output/RentEvolution_100_720p.mp4)

### Ideas explored

- **Aging and death:** if households could die, their homes would be freed up
  and new households with different budgets would take their place. That
  should add price fluctuations. The effect would show up only when it changes
  offers, and with many households, individual changes would partly average
  out.

## Render Manim scenes

Render the 10-year animation and rent graph:

```bash
manimgl -w --hd rent_evolution.py RentEvolution --file_name RentEvolution_HD
manimgl -s -w --hd rent_average_graph.py RentAverageGraph --file_name rent_statistics
```

Render the 100-year animation and graph:

```bash
manimgl -w -m --fps 15 rent_evolution_100.py RentEvolution100 --file_name RentEvolution_100_720p
manimgl -s -w --hd rent_average_graph_100.py RentAverageGraph100 --file_name rent_statistics_100
```

Render the France grid as a PNG:

```bash
manimgl -s -w --hd grid.py FranceGrid --file_name france_10x10
```

Render the 10×10 attractivity and rent grids:

```bash
manimgl -s -w --hd square_grid.py SquareGrid10x10 --file_name square_grid
manimgl -s -w --hd rent_grid.py RentGrid --file_name rent_grid
```
