import math
import csv
import json
from pathlib import Path
import Rhino
import rhinoscriptsyntax as rs
import scriptcontext as sc

from System import Guid
from System.Drawing import Color


# DESIGN SETTINGS

PANEL_SIZE = 1.2

unit_scale = Rhino.RhinoMath.UnitScale(
    Rhino.UnitSystem.Meters,
    sc.doc.ModelUnitSystem
)

tolerance = sc.doc.ModelAbsoluteTolerance


# DESIGN VALIDATION

def validate_panel(aperture_mm, rotation, config):

    errors = []

    if aperture_mm < config["minimum_allowed_aperture"]:
        errors.append("Aperture too small")

    if aperture_mm > config["maximum_allowed_aperture"]:
        errors.append("Aperture too large")

    if rotation < config["minimum_allowed_rotation"]:
        errors.append("Rotation too low")

    if rotation > config["maximum_allowed_rotation"]:
        errors.append("Rotation too high")

    return errors


# CREATE VALIDATION LAYERS

def create_layer(name, color):

    index = sc.doc.Layers.FindByFullPath(name, -1)

    if index >= 0:
        return index

    layer = Rhino.DocObjects.Layer()
    layer.Name = name
    layer.Color = color

    return sc.doc.Layers.Add(layer)


# CREATE AND CHECK PANEL GEOMETRY

def create_panel(x, y, aperture_mm, rotation):

    size = PANEL_SIZE * unit_scale
    opening = aperture_mm / 1000 * unit_scale

    angle = math.radians(rotation)

    # Check whether the rotated opening fits
    span = opening * (
        abs(math.cos(angle)) +
        abs(math.sin(angle))
    )

    if opening <= 0 or span >= size - tolerance:
        return None

    center = Rhino.Geometry.Point3d(
        x * unit_scale,
        0,
        y * unit_scale
    )

    plane = Rhino.Geometry.Plane(
        center,
        Rhino.Geometry.Vector3d.XAxis,
        Rhino.Geometry.Vector3d.ZAxis
    )

    outer_interval = Rhino.Geometry.Interval(
        -size / 2,
        size / 2
    )

    outer_curve = Rhino.Geometry.Rectangle3d(
        plane,
        outer_interval,
        outer_interval
    ).ToNurbsCurve()

    inner_interval = Rhino.Geometry.Interval(
        -opening / 2,
        opening / 2
    )

    inner_curve = Rhino.Geometry.Rectangle3d(
        plane,
        inner_interval,
        inner_interval
    ).ToNurbsCurve()

    transform = Rhino.Geometry.Transform.Rotation(
        angle,
        plane.Normal,
        center
    )

    inner_curve.Transform(transform)

    breps = Rhino.Geometry.Brep.CreatePlanarBreps(
        [outer_curve, inner_curve],
        tolerance
    )

    if not breps or len(breps) != 1:
        return None

    brep = breps[0]

    if not brep.IsValid:
        return None

    # Verify one face and two boundary loops
    if brep.Faces.Count != 1 or brep.Loops.Count != 2:
        return None

    # Verify the actual surface area
    properties = Rhino.Geometry.AreaMassProperties.Compute(
        brep
    )

    if properties is None:
        return None

    actual_area = properties.Area
    properties.Dispose()

    expected_area = size**2 - opening**2

    if not math.isclose(
        actual_area,
        expected_area,
        rel_tol=1e-6,
        abs_tol=1e-6
    ):
        return None

    return brep


# MAIN WORKFLOW

def main():

    csv_path = rs.OpenFileName(
        "Select panel_data.csv",
        "CSV Files (*.csv)|*.csv||"
    )

    if not csv_path:
        print("No CSV selected")
        return
    config_path = Path(csv_path).parent.parent / "config.json"

    if not config_path.exists():
        print("Configuration file not found:", config_path)
        return

    with open(config_path, "r", encoding="utf-8") as file:
        config = json.load(file)

    print("Configuration loaded:", config_path)

    with open(csv_path, "r", newline="",
              encoding="utf-8-sig") as file:

        records = list(csv.DictReader(file))

    valid_layer = create_layer(
        "AES_Valid_Panels",
        Color.FromArgb(55, 150, 100)
    )

    invalid_layer = create_layer(
        "AES_Invalid_Panels",
        Color.FromArgb(210, 65, 65)
    )

    if valid_layer < 0 or invalid_layer < 0:
        print("Layer creation failed")
        return

    valid_count = 0
    invalid_count = 0
    failed_count = 0

    rs.EnableRedraw(False)

    try:

        for record in records:

            panel_id = record["panel_id"]

            x = float(record["x"])
            y = float(record["y"])

            aperture = float(record["aperture_mm"])
            rotation = float(record["rotation_degrees"])

            errors = validate_panel(
                aperture,
                rotation,
                config
            )

            brep = create_panel(
                x,
                y,
                aperture,
                rotation
            )

            if brep is None:

                failed_count += 1

                print(
                    "Geometry failed:",
                    panel_id
                )

                continue

            attributes = Rhino.DocObjects.ObjectAttributes()

            attributes.Name = "Panel_" + panel_id

            if errors:
                attributes.LayerIndex = invalid_layer
                status = "invalid"
            else:
                attributes.LayerIndex = valid_layer
                status = "valid"

            attributes.SetUserString(
                "Panel_ID", panel_id
            )

            attributes.SetUserString(
                "Aperture_mm", str(aperture)
            )

            attributes.SetUserString(
                "Rotation_degrees", str(rotation)
            )

            attributes.SetUserString(
                "Status", status
            )

            attributes.SetUserString(
                "Errors", "; ".join(errors)
            )

            object_id = sc.doc.Objects.AddBrep(
                brep,
                attributes
            )

            if object_id == Guid.Empty:
                failed_count += 1
                continue

            if errors:
                invalid_count += 1
            else:
                valid_count += 1

    finally:
        rs.EnableRedraw(True)

    sc.doc.Views.Redraw()

    print("------------------------------")
    print("ADAPTIVE ENVELOPE VALIDATION")
    print("------------------------------")
    print("Total records:", len(records))
    print("Created panels:", valid_count + invalid_count)
    print("Valid panels:", valid_count)
    print("Invalid panels:", invalid_count)
    print("Geometry failures:", failed_count)


main()
