import math
import csv
from pathlib import Path


def calculate_distance(panel_center, attractor):
    dx = attractor[0] - panel_center[0]
    dy = attractor[1] - panel_center[1]

    return math.sqrt(dx**2 + dy**2)


def normalize(value, minimum, maximum):
    if maximum == minimum:
        return 0.0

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


def generate_panel_grid(columns, rows, spacing_x, spacing_y):
    positions = []

    for row in range(rows):
        for column in range(columns):

            x = column * spacing_x
            y = row * spacing_y

            positions.append((x, y))

    return positions


def export_to_csv(panels):
    output_folder = Path("output")
    output_folder.mkdir(exist_ok=True)

    file_path = output_folder / "panel_data.csv"

    with open(file_path, "w", newline="") as csv_file:
        writer = csv.writer(csv_file)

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


# --------------------------------------------------
# FACADE SETTINGS
# --------------------------------------------------

columns = 20
rows = 15

spacing_x = 1.5
spacing_y = 1.5

# 20 × 15 = 300 panels
panel_positions = generate_panel_grid(
    columns,
    rows,
    spacing_x,
    spacing_y
)

# Attractor roughly near centre of facade
attractor = (14.25, 10.5)

# Aperture range in millimetres
minimum_aperture = 200
maximum_aperture = 800

# Rotation range in degrees
minimum_rotation = 0
maximum_rotation = 45


# --------------------------------------------------
# DISTANCE ANALYSIS
# --------------------------------------------------

distances = []

for position in panel_positions:
    distance = calculate_distance(position, attractor)
    distances.append(distance)


minimum_distance = min(distances)
maximum_distance = max(distances)


# --------------------------------------------------
# PANEL GENERATION
# --------------------------------------------------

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


# --------------------------------------------------
# SUMMARY
# --------------------------------------------------

valid_panels = 0
invalid_panels = 0

for panel in panels:

    if panel["status"] == "valid":
        valid_panels += 1
    else:
        invalid_panels += 1


print("Adaptive Envelope Design System")
print("-------------------------------")
print("Columns:", columns)
print("Rows:", rows)
print("Total panels:", len(panels))
print("Valid panels:", valid_panels)
print("Invalid panels:", invalid_panels)
print("Minimum distance:", round(minimum_distance, 3))
print("Maximum distance:", round(maximum_distance, 3))


# Export all 300 panels
export_to_csv(panels)