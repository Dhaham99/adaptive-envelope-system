import math
import csv
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import json

config_path = Path(__file__).resolve().parent.parent / "config.json"

with open(config_path, "r", encoding="utf-8") as file:
    config = json.load(file)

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
    minimum_allowed_aperture = config["minimum_allowed_aperture"]
    maximum_allowed_aperture = config["maximum_allowed_aperture"]

    minimum_allowed_rotation = config["minimum_allowed_rotation"]
    maximum_allowed_rotation = config["maximum_allowed_rotation"]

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

def create_facade_visualization(panels, attractor):
    output_folder = Path("output")
    output_folder.mkdir(exist_ok=True)

    file_path = output_folder / "facade_analysis.png"

    x_values = []
    y_values = []
    aperture_values = []

    for panel in panels:
        x_values.append(panel["position"][0])
        y_values.append(panel["position"][1])
        aperture_values.append(panel["aperture"])

    plt.figure(figsize=(12, 8))

    scatter = plt.scatter(
        x_values,
        y_values,
        c=aperture_values,
        s=100
    )

    plt.scatter(
        attractor[0],
        attractor[1],
        marker="x",
        s=200,
        label="Attractor"
    )

    plt.colorbar(scatter, label="Aperture Size (mm)")
    plt.xlabel("Facade X Position")
    plt.ylabel("Facade Y Position")
    plt.title("Adaptive Envelope System — Aperture Distribution")
    plt.legend()
    plt.axis("equal")

    plt.savefig(
        file_path,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    print("Visualisation exported to:", file_path)
def create_panel_geometry_visualization(panels, attractor):
    output_folder = Path("output")
    output_folder.mkdir(exist_ok=True)

    file_path = output_folder / "facade_panels.png"

    panel_width = 1.2
    panel_height = 1.2

    fig, ax = plt.subplots(figsize=(14, 9))

    for panel in panels:
        x = panel["position"][0]
        y = panel["position"][1]

        aperture_size = panel["aperture"] / 1000
        rotation = panel["rotation"]

        # Outer panel boundary
        outer_panel = Rectangle(
            (
                x - panel_width / 2,
                y - panel_height / 2
            ),
            panel_width,
            panel_height,
            fill=False,
            linewidth=0.5
        )

        ax.add_patch(outer_panel)

        # Aperture
        aperture = Rectangle(
            (
                x - aperture_size / 2,
                y - aperture_size / 2
            ),
            aperture_size,
            aperture_size,
            angle=rotation,
            rotation_point="center",
            fill=False,
            linewidth=1
        )

        ax.add_patch(aperture)

    ax.scatter(
        attractor[0],
        attractor[1],
        marker="x",
        s=120,
        label="Attractor"
    )

    ax.set_title(
        "Adaptive Envelope System — Panel + Aperture Geometry"
    )

    ax.set_xlabel("Facade X Position")
    ax.set_ylabel("Facade Y Position")
    ax.set_aspect("equal")
    ax.legend()
    ax.autoscale_view()

    plt.savefig(
        file_path,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    print(
        "Panel geometry visualisation exported to:",
        file_path
    )
# --------------------------------------------------
# FACADE SETTINGS
# --------------------------------------------------

columns = config["columns"]
rows = config["rows"]

spacing_x = config["spacing_x"]
spacing_y = config["spacing_y"]

panel_positions = generate_panel_grid(
    columns,
    rows,
    spacing_x,
    spacing_y
)

attractor = (
    config["attractor_x"],
    config["attractor_y"]
)

minimum_aperture = config["minimum_aperture"]
maximum_aperture = config["maximum_aperture"]

minimum_rotation = config["minimum_rotation"]
maximum_rotation = config["maximum_rotation"]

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
create_facade_visualization(
    panels,
    attractor
)
create_panel_geometry_visualization(
    panels,
    attractor
)