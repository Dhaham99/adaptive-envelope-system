import math
import csv
from pathlib import Path


def calculate_distance(panel_center, attractor):
    dx = attractor[0] - panel_center[0]
    dy = attractor[1] - panel_center[1]

    return math.sqrt(dx**2 + dy**2)


def normalize(value, minimum, maximum):
    return (value - minimum) / (maximum - minimum)


def remap(normalized_value, target_min, target_max):
    return target_min + normalized_value * (target_max - target_min)


def validate_panel(aperture, rotation):
    minimum_allowed_aperture = 250
    maximum_allowed_aperture = 750

    minimum_allowed_rotation = 0
    maximum_allowed_rotation = 40

    errors = []

    if aperture < minimum_allowed_aperture:
        errors.append("Aperture too small")

    if aperture > maximum_allowed_aperture:
        errors.append("Aperture too large")

    if rotation < minimum_allowed_rotation:
        errors.append("Rotation too low")

    if rotation > maximum_allowed_rotation:
        errors.append("Rotation too high")

    if len(errors) == 0:
        return "valid", []

    return "invalid", errors


def export_to_csv(panels):
    output_folder = Path("output")

    # Create the output folder if it does not exist
    output_folder.mkdir(exist_ok=True)

    file_path = output_folder / "panel_data.csv"

    with open(file_path, "w", newline="") as csv_file:
        writer = csv.writer(csv_file)

        # Column headings
        writer.writerow([
            "panel_id",
            "x",
            "y",
            "distance",
            "normalized",
            "aperture_mm",
            "rotation_degrees",
            "status",
            "errors"
        ])

        # Panel data
        for panel in panels:
            writer.writerow([
                panel["id"],
                panel["position"][0],
                panel["position"][1],
                round(panel["distance"], 3),
                round(panel["normalized"], 3),
                round(panel["aperture"], 1),
                round(panel["rotation"], 1),
                panel["status"],
                "; ".join(panel["errors"])
            ])

    print("CSV exported to:", file_path)


# Attractor point
attractor = (5.0, 7.0)

# Panel centre coordinates
panel_positions = [
    (2.0, 3.0),
    (4.0, 6.0),
    (8.0, 2.0),
    (10.0, 10.0),
]

# Aperture generation range
minimum_aperture = 200
maximum_aperture = 800

# Rotation generation range
minimum_rotation = 0
maximum_rotation = 45


# Calculate distances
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

    status, errors = validate_panel(
        aperture,
        rotation
    )

    panel = {
        "id": index + 1,
        "position": position,
        "distance": distance,
        "normalized": normalized_distance,
        "aperture": aperture,
        "rotation": rotation,
        "status": status,
        "errors": errors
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

    if panel["errors"]:
        print("Errors:", panel["errors"])

    print("---")


# Export results
export_to_csv(panels)
