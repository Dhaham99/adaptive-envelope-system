import math


def calculate_distance(panel_center, attractor):
    dx = attractor[0] - panel_center[0]
    dy = attractor[1] - panel_center[1]

    distance = math.sqrt(dx**2 + dy**2)

    return distance


def normalize(value, minimum, maximum):
    return (value - minimum) / (maximum - minimum)


# Attractor point
attractor = (5.0, 7.0)

# Panel centre coordinates
panels = [
    (2.0, 3.0),
    (4.0, 6.0),
    (8.0, 2.0),
    (10.0, 10.0),
]


# Calculate all distances
distances = []

for panel in panels:
    distance = calculate_distance(panel, attractor)
    distances.append(distance)


# Find the smallest and largest distances
minimum_distance = min(distances)
maximum_distance = max(distances)


# Normalise each distance
for panel, distance in zip(panels, distances):

    normalized_distance = normalize(
        distance,
        minimum_distance,
        maximum_distance
    )

    print("Panel:", panel)
    print("Distance:", round(distance, 3))
    print("Normalized:", round(normalized_distance, 3))
    print("---")
    