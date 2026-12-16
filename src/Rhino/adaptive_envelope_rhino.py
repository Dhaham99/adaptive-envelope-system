import math
import Rhino
import scriptcontext as sc


# --------------------------------------------------
# UNIT CONVERSION
# --------------------------------------------------

unit_scale = Rhino.RhinoMath.UnitScale(
    Rhino.UnitSystem.Meters,
    sc.doc.ModelUnitSystem
)

tolerance = sc.doc.ModelAbsoluteTolerance


# --------------------------------------------------
# COMPUTATIONAL FUNCTIONS
# --------------------------------------------------

def calculate_distance(point, attractor):
    dx = attractor[0] - point[0]
    dy = attractor[1] - point[1]

    return math.sqrt(dx**2 + dy**2)


def normalize(value, minimum, maximum):
    if maximum == minimum:
        return 0.0

    return (value - minimum) / (maximum - minimum)


def remap(value, target_min, target_max):
    return target_min + value * (target_max - target_min)


def generate_panel_grid(columns, rows, spacing_x, spacing_y):
    positions = []

    for row in range(rows):
        for column in range(columns):
            x = column * spacing_x
            y = row * spacing_y

            positions.append((x, y))

    return positions


# --------------------------------------------------
# CREATE RHINO PANEL
# --------------------------------------------------

def create_panel(position, aperture_size_m, rotation_degrees):

    panel_width = 1.2 * unit_scale
    panel_height = 1.2 * unit_scale
    aperture_size = aperture_size_m * unit_scale

    center = Rhino.Geometry.Point3d(
        position[0] * unit_scale,
        0,
        position[1] * unit_scale
    )

    # Vertical X-Z facade plane
    facade_plane = Rhino.Geometry.Plane(
        center,
        Rhino.Geometry.Vector3d.XAxis,
        Rhino.Geometry.Vector3d.ZAxis
    )

    # Outer panel
    outer_x = Rhino.Geometry.Interval(
        -panel_width / 2,
        panel_width / 2
    )

    outer_y = Rhino.Geometry.Interval(
        -panel_height / 2,
        panel_height / 2
    )

    outer_rectangle = Rhino.Geometry.Rectangle3d(
        facade_plane,
        outer_x,
        outer_y
    )

    outer_curve = outer_rectangle.ToNurbsCurve()

    # Aperture
    inner_x = Rhino.Geometry.Interval(
        -aperture_size / 2,
        aperture_size / 2
    )

    inner_y = Rhino.Geometry.Interval(
        -aperture_size / 2,
        aperture_size / 2
    )

    inner_rectangle = Rhino.Geometry.Rectangle3d(
        facade_plane,
        inner_x,
        inner_y
    )

    inner_curve = inner_rectangle.ToNurbsCurve()

    # Rotate opening
    rotation_radians = math.radians(rotation_degrees)

    rotation = Rhino.Geometry.Transform.Rotation(
        rotation_radians,
        facade_plane.Normal,
        center
    )

    inner_curve.Transform(rotation)

    # Build planar panel with hole
    panel_breps = Rhino.Geometry.Brep.CreatePlanarBreps(
        [outer_curve, inner_curve],
        tolerance
    )

    if not panel_breps:
        return False

    for brep in panel_breps:
        sc.doc.Objects.AddBrep(brep)

    return True


# --------------------------------------------------
# FACADE SETTINGS
# --------------------------------------------------

columns = 20
rows = 15

spacing_x = 1.5
spacing_y = 1.5

attractor = (
    14.25,
    10.5
)

minimum_aperture = 0.2
maximum_aperture = 0.8

minimum_rotation = 0.0
maximum_rotation = 45.0


# --------------------------------------------------
# GENERATE PANEL POSITIONS
# --------------------------------------------------

panel_positions = generate_panel_grid(
    columns,
    rows,
    spacing_x,
    spacing_y
)


# --------------------------------------------------
# DISTANCE ANALYSIS
# --------------------------------------------------

distances = []

for position in panel_positions:
    distance = calculate_distance(
        position,
        attractor
    )

    distances.append(distance)


minimum_distance = min(distances)
maximum_distance = max(distances)


# --------------------------------------------------
# GENERATE RHINO GEOMETRY
# --------------------------------------------------

created_panels = 0
failed_panels = 0


for position in panel_positions:

    distance = calculate_distance(
        position,
        attractor
    )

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

    success = create_panel(
        position,
        aperture,
        rotation
    )

    if success:
        created_panels += 1
    else:
        failed_panels += 1


# --------------------------------------------------
# FINISH
# --------------------------------------------------

sc.doc.Views.Redraw()

print("Adaptive Envelope System")
print("------------------------")
print("Columns:", columns)
print("Rows:", rows)
print("Requested panels:", len(panel_positions))
print("Created panels:", created_panels)
print("Failed panels:", failed_panels)
print("Minimum distance:", round(minimum_distance, 3))
print("Maximum distance:", round(maximum_distance, 3))