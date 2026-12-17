"""OpenMC geometry for the OKTAVIAN Si-60 neutron and gamma configurations."""

import numpy as np
import openmc

from benchmark_data import (
    ROOM_TEMPERATURE,
    TARGET_THICKNESS,
    NEUTRON_FRONT,
    NEUTRON_BACK,
    NEUTRON_RADIUS,
    GAMMA_FRONT,
    GAMMA_BACK,
    GAMMA_RADIUS,
    build_materials,
)


def material(name, composition):
    mat = openmc.Material(name=name, temperature=ROOM_TEMPERATURE)
    for nuclide, density in composition.items():
        mat.add_nuclide(nuclide, density)
    mat.set_density("sum")
    return mat


def plane_along(name, normal, distance):
    """Create a plane normal to a unit vector at its signed distance."""
    return openmc.Plane(name=name, a=normal[0], b=normal[1], c=normal[2], d=distance)


def box_region(name, x_bounds, y_bounds, z_bounds):
    """Create an axis-aligned rectangular-parallelepiped region."""
    x_min = openmc.XPlane(name=f"{name} x min", x0=x_bounds[0])
    x_max = openmc.XPlane(name=f"{name} x max", x0=x_bounds[1])
    y_min = openmc.YPlane(name=f"{name} y min", y0=y_bounds[0])
    y_max = openmc.YPlane(name=f"{name} y max", y0=y_bounds[1])
    z_min = openmc.ZPlane(name=f"{name} z min", z0=z_bounds[0])
    z_max = openmc.ZPlane(name=f"{name} z max", z0=z_bounds[1])
    return +x_min & -x_max & +y_min & -y_max & +z_min & -z_max


def local_box_region(name, x_bounds, y_bounds, z_bounds, basis):
    """Create a box whose coordinates are projections onto an orthonormal basis."""
    x_axis, y_axis, z_axis = basis
    x_min = plane_along(f"{name} local x min", x_axis, x_bounds[0])
    x_max = plane_along(f"{name} local x max", x_axis, x_bounds[1])
    y_min = plane_along(f"{name} local y min", y_axis, y_bounds[0])
    y_max = plane_along(f"{name} local y max", y_axis, y_bounds[1])
    z_min = plane_along(f"{name} local z min", z_axis, z_bounds[0])
    z_max = plane_along(f"{name} local z max", z_axis, z_bounds[1])
    return +x_min & -x_max & +y_min & -y_max & +z_min & -z_max


def frustum_surface(name, axis, base_distance, length, base_radius, end_radius):
    """Create the infinite cone underlying a coaxial truncated cone."""
    slope = (end_radius - base_radius) / length
    apex_distance = base_distance - base_radius / slope
    apex = axis * apex_distance
    return openmc.Cone(
        name=name,
        x0=apex[0],
        y0=apex[1],
        z0=apex[2],
        dx=axis[0],
        dy=axis[1],
        dz=axis[2],
        r2=slope**2,
    )


def union(regions):
    """Return the Boolean union of a nonempty sequence of regions."""
    result = regions[0]
    for region in regions[1:]:
        result = result | region
    return result


def build_geometry(gamma):
    materials = build_materials(material, gamma)

    # Surfaces and regions
    # The deuteron beam travels along +y.
    target_front = openmc.YPlane(name="Target front", y0=0.0)
    target_back = openmc.YPlane(name="Target back", y0=TARGET_THICKNESS)
    backing_back = openmc.YPlane(name="Copper backing back", y0=0.0211)
    tube_cap_end = openmc.YPlane(name="Beam-tube cap end", y0=0.1211)
    tube_start = openmc.YPlane(name="Beam-tube upstream end", y0=-200.0)
    target_radius = openmc.YCylinder(name="Target radius", r=1.5)
    tube_inner = openmc.YCylinder(name="Beam-tube inner radius", r=1.5)
    tube_outer = openmc.YCylinder(name="Beam-tube outer radius", r=1.6)
    duct_inner = openmc.YCylinder(name="Beam-duct inner radius", r=5.55)
    duct_outer = openmc.YCylinder(name="Beam-duct outer radius", r=5.75)
    cavity_inner = openmc.Sphere(name="Central cavity", r=10.0)
    inner_vessel_outer = openmc.Sphere(name="Inner vessel outer surface", r=10.2)
    silicon_outer = openmc.Sphere(name="Silicon outer surface", r=30.0)
    vessel_outer = openmc.Sphere(name="Outer vessel surface", r=30.5)

    target_region = +target_front & -target_back & -target_radius
    backing_region = +target_back & -backing_back & -target_radius
    beam_tube_region = (+backing_back & -tube_cap_end & -tube_outer) | (
        -tube_outer & +tube_inner & -backing_back & +tube_start
    )
    beam_duct_air_region = (
        -target_front & -duct_inner & +cavity_inner & -vessel_outer & ~beam_tube_region
    )
    inner_vessel_region = (
        (+cavity_inner & -inner_vessel_outer & +duct_inner & -target_front)
        | (+cavity_inner & -inner_vessel_outer & +target_front)
        | (+duct_inner & -duct_outer & +cavity_inner & -vessel_outer & -target_front)
    )
    sample_region = (
        +inner_vessel_outer
        & -silicon_outer
        & ~beam_tube_region
        & ~beam_duct_air_region
        & ~inner_vessel_region
    )
    outer_vessel_region = (
        +silicon_outer
        & -vessel_outer
        & ~beam_tube_region
        & ~beam_duct_air_region
        & ~inner_vessel_region
    )

    # The detector axis is 55 degrees from +y. The NaI collimator occupies
    # the position of the iron/paraffin pre-collimator in the neutron case.
    angle = np.deg2rad(55.0)
    local_x = np.array([0.0, 0.0, 1.0])
    local_y = np.array([-np.sin(angle), np.cos(angle), 0.0])
    local_z = np.cross(local_x, local_y)
    detector_basis = (local_x, local_y, local_z)

    inner_frustum = frustum_surface(
        "Inner collimator frustum", local_y, 550.0, 550.0, 18.5, 7.0
    )
    outer_frustum = frustum_surface(
        "Outer collimator frustum", local_y, 550.0, 550.0, 18.5, 12.0
    )
    shield_box_20 = box_region(
        "Shield box 20", (-773.55, -713.55), (370.0, 700.0), (-150.0, 150.0)
    )
    shield_box_21 = box_region(
        "Shield box 21", (-853.55, -773.55), (335.0, 524.0), (-150.0, 150.0)
    )
    shield_box_22 = box_region(
        "Shield box 22", (-853.55, -773.55), (-200.0, 800.0), (-150.0, 150.0)
    )
    housing_front = openmc.XPlane(name="Housing global-x front", x0=-853.55)
    housing_local_front = plane_along("Housing local-y front", local_y, 1070.0)
    housing_box_25 = local_box_region(
        "Housing box 25", (-40.0, 40.0), (1070.0, 1130.0), (-40.0, 40.0), detector_basis
    )
    housing_box_26 = local_box_region(
        "Housing box 26", (-36.0, 36.0), (1074.0, 1126.0), (-36.0, 36.0), detector_basis
    )
    housing_box_27 = local_box_region(
        "Housing box 27", (-32.0, 32.0), (1078.0, 1122.0), (-32.0, 32.0), detector_basis
    )
    detector_front = plane_along("NE-218 front", local_y, NEUTRON_FRONT)
    detector_back = plane_along("NE-218 back", local_y, NEUTRON_BACK)
    detector_radius = openmc.Cylinder(
        name="NE-218 radius",
        dx=local_y[0],
        dy=local_y[1],
        dz=local_y[2],
        r=NEUTRON_RADIUS,
    )
    if gamma:
        nai_collimator_435 = plane_along("Gamma collimator 435 cm", local_y, 435.0)
        nai_collimator_440 = plane_along("Gamma collimator 440 cm", local_y, 440.0)
        nai_collimator_485 = plane_along("Gamma collimator 485 cm", local_y, 485.0)
        nai_collimator_545 = plane_along("Gamma collimator 545 cm", local_y, 545.0)
        nai_collimator_560 = plane_along("Gamma collimator 560 cm", local_y, 560.0)
        nai_detector_front = plane_along("NaI detector front", local_y, GAMMA_FRONT)
        nai_detector_back = plane_along("NaI detector back", local_y, GAMMA_BACK)
        nai_collimator_655 = plane_along("Gamma collimator 655 cm", local_y, 655.0)
        nai_detector_radius = openmc.Cylinder(
            name="NaI detector radius",
            dx=local_y[0],
            dy=local_y[1],
            dz=local_y[2],
            r=GAMMA_RADIUS,
        )
        nai_lead_inner = openmc.Cylinder(
            name="NaI lead inner radius",
            dx=local_y[0],
            dy=local_y[1],
            dz=local_y[2],
            r=4.0,
        )
        nai_lead_outer = openmc.Cylinder(
            name="NaI lead outer radius",
            dx=local_y[0],
            dy=local_y[1],
            dz=local_y[2],
            r=6.0,
        )
        nai_concrete_inner = openmc.Cylinder(
            name="NaI concrete inner radius",
            dx=local_y[0],
            dy=local_y[1],
            dz=local_y[2],
            r=42.0,
        )
        nai_polyethylene_inner = openmc.Cylinder(
            name="NaI polyethylene inner radius",
            dx=local_y[0],
            dy=local_y[1],
            dz=local_y[2],
            r=25.0,
        )
        nai_collimator_outer = openmc.Cylinder(
            name="NaI collimator outer radius",
            dx=local_y[0],
            dy=local_y[1],
            dz=local_y[2],
            r=50.0,
        )
        nai_inner_frustum = frustum_surface(
            "NaI inner collimator frustum", local_y, 0.0, 545.0, 60.0, 4.0
        )
        nai_outer_frustum = frustum_surface(
            "NaI outer collimator frustum", local_y, 0.0, 545.0, 60.0, 6.0
        )

    else:
        precollimator_front = plane_along(
            "Neutron pre-collimator front", local_y, 550.0
        )
        precollimator_interface = plane_along(
            "Neutron pre-collimator material interface", local_y, 565.0
        )
        precollimator_back = plane_along("Neutron pre-collimator back", local_y, 660.0)
        precollimator_inner = openmc.Cylinder(
            name="Neutron pre-collimator aperture",
            dx=local_y[0],
            dy=local_y[1],
            dz=local_y[2],
            r=18.5,
        )
        precollimator_outer = openmc.Cylinder(
            name="Neutron pre-collimator outer radius",
            dx=local_y[0],
            dy=local_y[1],
            dz=local_y[2],
            r=50.0,
        )

    collimator_iron_region = shield_box_20 & +inner_frustum & -outer_frustum
    collimator_heavy_region = shield_box_20 & +outer_frustum
    upstream_heavy_region = shield_box_21
    ordinary_shield_region = shield_box_22 & ~shield_box_21 & +inner_frustum
    downstream_iron_region = (
        +inner_frustum & -outer_frustum & -housing_front & -housing_local_front
    )
    paraffin_housing_region = (
        housing_box_25 & ~housing_box_26 & +inner_frustum & -housing_front
    )
    concrete_housing_region = housing_box_26 & ~housing_box_27 & +inner_frustum
    detector_region = +detector_front & -detector_back & -detector_radius
    if gamma:
        nai_detector_region = (
            +nai_detector_front & -nai_detector_back & -nai_detector_radius
        )
        nai_polyethylene_region = (
            +nai_collimator_435
            & -nai_collimator_545
            & +nai_polyethylene_inner
            & -nai_collimator_outer
        )
        nai_concrete_region = (
            -nai_detector_front
            & +nai_collimator_560
            & +nai_concrete_inner
            & -nai_collimator_outer
        ) | (
            +nai_collimator_440
            & -nai_collimator_485
            & +nai_outer_frustum
            & -nai_polyethylene_inner
        )
        nai_paraffin_region = (
            -nai_collimator_545
            & +nai_collimator_485
            & +nai_outer_frustum
            & -nai_polyethylene_inner
        ) | (
            -nai_collimator_outer
            & -nai_collimator_655
            & +nai_collimator_560
            & ~nai_concrete_region
            & +nai_lead_outer
        )
        nai_lead_region = (
            +nai_collimator_545
            & -nai_collimator_655
            & +nai_lead_inner
            & -nai_lead_outer
        ) | (
            +nai_inner_frustum
            & -nai_outer_frustum
            & +nai_collimator_435
            & -nai_collimator_545
        )
        nai_stainless_steel_region = (
            -nai_collimator_560
            & +nai_collimator_545
            & -nai_collimator_outer
            & +nai_lead_outer
        ) | (
            +nai_collimator_435
            & -nai_collimator_440
            & +nai_outer_frustum
            & -nai_polyethylene_inner
        )

    else:
        precollimator_iron_region = (
            +precollimator_front
            & -precollimator_interface
            & +precollimator_inner
            & -precollimator_outer
        )
        precollimator_paraffin_region = (
            +precollimator_interface
            & -precollimator_back
            & +precollimator_inner
            & -precollimator_outer
        )

    # Cells
    regions_and_fills = [
        ("Ti-T target", target_region, materials["tritium_titanium"]),
        ("Copper target backing", backing_region, materials["copper"]),
        ("Stainless-steel beam tube", beam_tube_region, materials["stainless_steel"]),
        ("Air-filled reentrant beam duct", beam_duct_air_region, materials["air"]),
        (
            "Inner vessel and duct wall",
            inner_vessel_region,
            materials["stainless_steel"],
        ),
        ("Granular silicon pile", sample_region, materials["silicon"]),
        (
            "Outer stainless-steel vessel",
            outer_vessel_region,
            materials["stainless_steel"],
        ),
        ("Iron main collimator", collimator_iron_region, materials["iron"]),
        (
            "Main heavy-concrete shield",
            collimator_heavy_region,
            materials["heavy_concrete"],
        ),
        (
            "Upstream heavy-concrete shield",
            upstream_heavy_region,
            materials["heavy_concrete"],
        ),
        (
            "Ordinary-concrete shield",
            ordinary_shield_region,
            materials["ordinary_concrete"],
        ),
        ("Downstream iron collimator", downstream_iron_region, materials["iron"]),
        ("Paraffin detector housing", paraffin_housing_region, materials["paraffin"]),
        (
            "Concrete detector housing",
            concrete_housing_region,
            materials["heavy_concrete"],
        ),
        ("NE-218 detector", detector_region, materials["ne218"]),
    ]
    if gamma:
        regions_and_fills.extend(
            [
                (
                    "Gamma-collimator polyethylene",
                    nai_polyethylene_region,
                    materials["polyethylene"],
                ),
                (
                    "Gamma-collimator paraffin",
                    nai_paraffin_region,
                    materials["paraffin"],
                ),
                ("Gamma-collimator lead", nai_lead_region, materials["lead"]),
                (
                    "Gamma-collimator stainless steel",
                    nai_stainless_steel_region,
                    materials["stainless_steel_316"],
                ),
                (
                    "Gamma-collimator concrete",
                    nai_concrete_region,
                    materials["ordinary_concrete"],
                ),
                ("NaI gamma detector", nai_detector_region, materials["nai"]),
            ]
        )
    else:
        regions_and_fills.extend(
            [
                (
                    "Iron neutron pre-collimator",
                    precollimator_iron_region,
                    materials["iron"],
                ),
                (
                    "Paraffin neutron pre-collimator",
                    precollimator_paraffin_region,
                    materials["paraffin"],
                ),
            ]
        )
    cells = [
        openmc.Cell(name=name, region=region, fill=fill)
        for name, region, fill in regions_and_fills
    ]

    detector_name = "NaI gamma detector" if gamma else "NE-218 detector"
    detector = next(cell for cell in cells if cell.name == detector_name)

    problem_boundary = openmc.Sphere(
        name="Problem boundary", r=2000.0, boundary_type="vacuum"
    )
    occupied_region = union([region for _, region, _ in regions_and_fills])
    cells.append(
        openmc.Cell(
            name="Atmosphere and central cavity",
            region=-problem_boundary & ~occupied_region,
            fill=materials["air"],
        )
    )
    return openmc.Geometry(cells, merge_surfaces=True), detector
