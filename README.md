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

### Ten-year run

The rent graph plots average, highest, and lowest house rent from the initial
state through year 10.

![Ten-year rent statistics](output/rent_statistics.png)

[Watch the 1080p ten-year housing animation](output/RentEvolution_HD.mp4)

### 100-year run

![100-year rent statistics](output/rent_statistics_100.png)

[Watch the 720p 100-year housing animation](output/RentEvolution_100_720p.mp4)

The animation shows each house's rent and resident (`Vac` means vacant), as
well as the growing population and yearly matching counts.

![Year 100 housing state](output/rent_evolution_100_preview.png)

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
