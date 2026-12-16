import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rent_average_graph import RentAverageGraph


class RentAverageGraph100(RentAverageGraph):
    """100-year version of the average/high/low rent graph."""

    YEARS = 100
