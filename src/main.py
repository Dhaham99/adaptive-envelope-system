import math


def calculate_distance(panel_center, attractor):
    dx = attractor[0] - panel_center[0]
    dy = attractor[1] - panel_center[1]

    distance = math.sqrt(dx**2 + dy**2)

    return distance


# Attractor point
attractor = (5.0, 7.0)

# Several panel centres
panels = [
    (2.0, 3.0),
    (4.0, 6.0),
    (8.0, 2.0),
    (10.0, 10.0),
]

# Calculate the distance for every panel
for panel in panels:
    distance = calculate_distance(panel, attractor)

    print("Panel:", panel)
    print("Distance:", distance)
    print("---")