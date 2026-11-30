import math


def calculate_distance(panel_center, attractor):
    dx = attractor[0] - panel_center[0]
    dy = attractor[1] - panel_center[1]

    return math.sqrt(dx**2 + dy**2)


def normalize(value, minimum, maximum):
    return (value - minimum) / (maximum - minimum)


def remap(normalized_value, target_min, target_max):
    return target_min + normalized_value * (target_max - target_min)


# Attractor point
attractor = (5.0, 7.0)

# Panel centre coordinates
panels = [
    (2.0, 3.0),
    (4.0, 6.0),
    (8.0, 2.0),
    (10.0, 10.0),
]

# Aperture range in millimetres
minimum_aperture = 200
maximum_aperture = 800

# Rotation range in degrees
minimum_rotation = 0
maximum_rotation = 45


# Calculate all distances
distances = []

for panel in panels:
    distance = calculate_distance(panel, attractor)
    distances.append(distance)


minimum_distance = min(distances)
maximum_distance = max(distances)


# Calculate aperture and rotation for every panel
for panel, distance in zip(panels, distances):

    normalized_distance = normalize(
        distance,
        minimum_distance,
        maximum_distance
    )

    aperture = remap(
        normalized_distance,
        minimum_aperture,
        maximum_aperture
    )

    rotation = remap(
        normalized_distance,
        minimum_rotation,
        maximum_rotation
    )

    print("Panel:", panel)
    print("Distance:", round(distance, 3))
    print("Normalized:", round(normalized_distance, 3))
    print("Aperture:", round(aperture, 1), "mm")
    print("Rotation:", round(rotation, 1), "degrees")
    print("---")
