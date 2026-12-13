import math

from manimlib import *


# Simplified Natural Earth outline for metropolitan France and Corsica,
# in longitude/latitude coordinates.
FRANCE_OUTLINE = [
    [
        (6.186320, 49.463803), (6.658230, 49.201958), (8.099279, 49.017784),
        (7.593676, 48.333019), (7.466759, 47.620582), (7.192202, 47.449766),
        (6.736571, 47.541801), (6.768714, 47.287708), (6.037389, 46.725779),
        (6.022609, 46.272990), (6.500100, 46.429673), (6.843593, 45.991147),
        (6.802355, 45.708580), (7.096652, 45.333099), (6.749955, 45.028518),
        (7.007562, 44.254767), (7.549596, 44.127901), (7.435185, 43.693845),
        (6.529245, 43.128892), (4.556963, 43.399651), (3.100411, 43.075201),
        (2.985999, 42.473015), (1.826793, 42.343385), (0.701591, 42.795734),
        (0.338047, 42.579546), (-1.502771, 43.034014), (-1.901351, 43.422802),
        (-1.384225, 44.022610), (-1.193798, 46.014918), (-2.225724, 47.064363),
        (-2.963276, 47.570327), (-4.491555, 47.954954), (-4.592350, 48.684160),
        (-3.295814, 48.901692), (-1.616511, 48.644421), (-1.933494, 49.776342),
        (-0.989469, 49.347376), (1.338761, 50.127173), (1.639001, 50.946606),
        (2.513573, 51.148506), (2.658422, 50.796848), (3.123252, 50.780363),
        (3.588184, 50.378992), (4.286023, 49.907497), (4.799222, 49.985373),
        (5.674052, 49.529484), (5.897759, 49.442667), (6.186320, 49.463803),
    ],
    [
        (8.746009, 42.628122), (9.390001, 43.009985), (9.560016, 42.152492),
        (9.229752, 41.380007), (8.775723, 41.583612), (8.544213, 42.256517),
        (8.746009, 42.628122),
    ],
]


def polygon_centroid(vertices):
    """Return a polygon's area centroid and unsigned area (shoelace formula)."""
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
    centroid = np.array([
        weighted_x / (3 * cross_sum),
        weighted_y / (3 * cross_sum),
        0,
    ])
    return centroid, abs(cross_sum) / 2


def point_in_polygon(point, vertices):
    """Ray-casting test for whether a 2D point is inside a polygon."""
    x, y = point
    inside = False
    previous = vertices[-1]
    for current in vertices:
        x1, y1 = previous
        x2, y2 = current
        if (y1 > y) != (y2 > y):
            crossing_x = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if x < crossing_x:
                inside = not inside
        previous = current
    return inside


def distance_decay(distance, decay_length=2.2):
    """Exponential decay: intensity = exp(-distance / decay_length)."""
    return math.exp(-distance / decay_length)


class FranceGrid(Scene):
    """A 10-by-10 square grid masked to metropolitan France."""

    def construct(self):
        # A local equirectangular projection keeps the France outline near scale.
        longitude_scale = math.cos(math.radians(46.7))
        projected = [
            [(longitude * longitude_scale, latitude) for longitude, latitude in ring]
            for ring in FRANCE_OUTLINE
        ]
        all_points = [point for ring in projected for point in ring]
        min_x = min(point[0] for point in all_points)
        max_x = max(point[0] for point in all_points)
        min_y = min(point[1] for point in all_points)
        max_y = max(point[1] for point in all_points)
        center_x = (min_x + max_x) / 2
        center_y = (min_y + max_y) / 2

        grid_size = 7.2
        grid_dimension = 10
        pitch = grid_size / grid_dimension
        scale = grid_size / max(max_x - min_x, max_y - min_y)

        def to_scene(point):
            return np.array([
                (point[0] - center_x) * scale,
                (point[1] - center_y) * scale,
                0,
            ])

        scene_polygons = [
            [to_scene(point)[:2] for point in ring]
            for ring in projected
        ]

        # Compute the multipolygon centroid as the area-weighted average of
        # each outline's shoelace centroid.
        centroid_sum = np.zeros(3)
        total_area = 0
        for polygon in scene_polygons:
            centroid, area = polygon_centroid(polygon)
            centroid_sum += centroid * area
            total_area += area
        centroid = centroid_sum / total_area

        cell_data = []
        for row in range(grid_dimension):
            y = grid_size / 2 - (row + 0.5) * pitch
            for column in range(grid_dimension):
                x = -grid_size / 2 + (column + 0.5) * pitch
                if not any(
                    point_in_polygon((x, y), polygon)
                    for polygon in scene_polygons
                ):
                    continue

                distance = np.linalg.norm(np.array([x, y]) - centroid[:2])
                intensity = distance_decay(distance)
                cell_data.append((x, y, intensity))

        # Normalize the grid's decay values so its closest cell(s) are red.
        min_intensity = min(item[2] for item in cell_data)
        max_intensity = max(item[2] for item in cell_data)
        squares = VGroup()
        for x, y, intensity in cell_data:
            color_strength = (intensity - min_intensity) / (
                max_intensity - min_intensity
            )
            color = interpolate_color(BLUE_E, RED, color_strength)
            square = Square(side_length=pitch * 0.88)
            square.move_to([x, y, 0])
            square.set_fill(color, opacity=0.95)
            square.set_stroke(WHITE, width=0.8)
            squares.add(square)

        outlines = VGroup()
        for polygon in scene_polygons:
            points = [np.array([x, y, 0]) for x, y in polygon]
            outline = VMobject()
            outline.set_points_as_corners(points + [points[0]])
            outline.set_stroke(WHITE, width=1.5)
            outlines.add(outline)

        self.add(squares, outlines, Dot(centroid, radius=0.06, color=RED))
        self.wait()
