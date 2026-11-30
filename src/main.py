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
panel_positions = [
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


# Calculate all distances first
distances = []

for position in panel_positions:
    distance = calculate_distance(position, attractor)
    distances.append(distance)


minimum_distance = min(distances)
maximum_distance = max(distances)


# Create structured panel data
panels = []

for index, position in enumerate(panel_positions):

    distance = calculate_distance(position, attractor)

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

    panel = {
        "id": index + 1,
        "position": position,
        "distance": distance,
        "normalized": normalized_distance,
        "aperture": aperture,
        "rotation": rotation,
        "status": "valid"
    }

    panels.append(panel)


# Print panel information
for panel in panels:

    print("Panel ID:", panel["id"])
    print("Position:", panel["position"])
    print("Distance:", round(panel["distance"], 3))
    print("Normalized:", round(panel["normalized"], 3))
    print("Aperture:", round(panel["aperture"], 1), "mm")
    print("Rotation:", round(panel["rotation"], 1), "degrees")
    print("Status:", panel["status"])
    print("---")
