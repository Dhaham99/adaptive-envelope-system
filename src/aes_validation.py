def validate_panel(aperture_mm, rotation, config):
    """Validate panel parameters against configured design limits."""

    errors = []

    if aperture_mm < config["minimum_allowed_aperture"]:
        errors.append("Aperture too small")

    if aperture_mm > config["maximum_allowed_aperture"]:
        errors.append("Aperture too large")

    if rotation < config["minimum_allowed_rotation"]:
        errors.append("Rotation too low")

    if rotation > config["maximum_allowed_rotation"]:
        errors.append("Rotation too high")

    status = "invalid" if errors else "valid"

    return status, errors