"""FNG/TUD SiC geometry shared by the four detector positions.

Dimensions in cm follow the SINBAD MCNP model except for the full experimental
light guide length. Adjacent regions of the same material are combined across
the original tally and importance subdivisions.
All carbon uses natural abundances, including the scintillator, light guide,
and steel for which the MCNP deck specifies C-12.
"""

import numpy as np
import mcdc

Surface = mcdc.Surface


def build_geometry(simulation, depth):
    """Install one detector at the specified depth and return its tally cell."""
    cells = []
    # Use a zero macroscopic cross section for both voids. An unfilled
    # cell currently loses particles during MC/DC geometry traversal.
    void = mcdc.Material(name="Void", number_density={"H1": 0.0})
    air = mcdc.Material(
        name="Air",
        number_density={"N14": 4.614e-5 * 0.788903, "O16": 4.614e-5 * 0.211097},
    )
    aluminum = mcdc.Material(name="Aluminum support", mass_density={"Al27": 0.7})
    concrete_weights = {
        "H1": 0.005358,
        "O16": 0.474193,
        "Na23": 0.016312,
        "Al27": 0.043491,
        "Si28": 0.299658,
        "K": 0.018031,
        "Fe56": 0.04,
    }
    concrete = mcdc.Material(
        name="Hall concrete",
        density=2.6,
        mass_fractions=normalized(concrete_weights),
    )

    # The generator and assembly share the air-filled box inside the hall.
    front = Surface.PlaneY(y=5.3)
    back = Surface.PlaneY(y=76.42)
    base = Surface.PlaneY(y=-14.1)
    bottom = Surface.PlaneZ(z=-22.86)
    top = Surface.PlaneZ(z=22.86)
    sides = +Surface.PlaneX(x=-22.86) & -Surface.PlaneX(x=22.86)
    block = sides & +bottom & -top & +front & -back
    detector, guide = add_assembly(cells, block, top, 5.3 + depth)

    housing = Surface.CylinderY(radius=17.7)
    add_generator(cells, base, front, housing, air, void)

    # The reduced-density aluminum stand spans the full width of the box.
    width = +Surface.PlaneX(x=-50.0) & -Surface.PlaneX(x=50.0)
    floor = Surface.PlaneZ(z=-50.0)
    ceiling = Surface.PlaneZ(z=50.0)
    box = width & +floor & -ceiling & +base & -back
    stand = width & +floor & -bottom & +front & -back
    generator = -housing & +base & -front
    cells.append(mcdc.Cell(name="Support", region=stand, fill=aluminum))
    # The light guide passes through the air box and ends in the hall.
    ambient = box & ~stand & ~block & ~generator & ~guide
    cells.append(mcdc.Cell(name="Ambient air", region=ambient, fill=air))

    # MCNP cell 854 is void, not air. The concrete extends 50 cm on each side.
    hall = hall_region(0.0, "none")
    outside = hall_region(50.0, "vacuum")
    cells.append(
        mcdc.Cell(name="Hall interior", region=hall & ~box & ~guide, fill=void)
    )
    cells.append(mcdc.Cell(name="Hall walls", region=outside & ~hall, fill=concrete))

    simulation.set_model(cells)
    return detector


# ======================================================================================
# SiC assembly and detector
# ======================================================================================


def add_assembly(cells, block, top, detector_y):
    """Only the selected detector position displaces SiC."""
    sic = mcdc.Material(
        name="SiC assembly",
        density=3.158,
        mass_fractions={
            "Si": 0.68889,
            "C": 0.30828,
            "B": 0.00190,
            "Al": 0.00079,
            "Fe": 0.00014,
        },
        temperature=293.6,
    )
    detector_clearance_air = mcdc.Material(
        name="Detector-clearance air",
        number_density={"N14": 3.969077e-5, "O16": 1.062057e-5},
        temperature=293.6,
    )

    # Convert the reported atom fractions to mass fractions using molar masses
    # in g/mol, preserving the bulk densities of the scintillator and guide.
    h1_mass = 1.007825
    carbon_mass = 12.011
    ne213 = mcdc.Material(
        name="NE213 active scintillator",
        density=0.874,
        mass_fractions=normalized({"H1": 0.548 * h1_mass, "C": 0.452 * carbon_mass}),
        temperature=293.6,
    )
    polyethylene = mcdc.Material(
        name="Polyethylene light guide",
        density=0.940,
        mass_fractions=normalized({"H1": 0.667 * h1_mass, "C": 0.333 * carbon_mass}),
        temperature=293.6,
    )

    # Surfaces 497 and 700 move together for P1 through P4.
    active = Surface.CylinderZ(center=[0.0, detector_y], radius=1.91)
    bore = Surface.CylinderZ(center=[0.0, detector_y], radius=2.5)
    half_height = 1.91
    lower = Surface.PlaneZ(z=-half_height)
    upper = Surface.PlaneZ(z=half_height)
    opening = -bore & +lower & -top
    # Extend the MCNP guide cross section over the measured 50 cm length.
    guide_end = Surface.PlaneZ(z=half_height + 50.0)
    guide = -active & +upper & -guide_end
    detector = mcdc.Cell(
        name="NE213 active volume", region=-active & +lower & -upper, fill=ne213
    )
    cells.extend(
        [
            detector,
            mcdc.Cell(name="SiC block", region=block & ~opening, fill=sic),
            mcdc.Cell(name="Light guide", region=guide, fill=polyethylene),
            mcdc.Cell(
                name="Detector clearance",
                region=opening & +active,
                fill=detector_clearance_air,
            ),
        ]
    )
    return detector, guide


# ======================================================================================
# Generator and cooling circuit
# ======================================================================================


def add_generator(cells, base, front, housing, air, void):
    """Model the target, beam tube and two cooling arms in the generator housing."""
    steel_weights = {
        "B10": 0.0000028,
        "B11": 0.0000287,
        "C": 0.0004,
        "Si28": 0.0041,
        "V51": 0.0016,
        "Cr50": 0.00724,
        "Cr52": 0.1407,
        "Cr54": 0.004,
        "Mn55": 0.0114,
        "Fe54": 0.04,
        "Fe56": 0.6243,
        "Fe57": 0.0148,
        "Fe58": 0.002,
        "Co59": 0.0014,
        "Ni58": 0.0725,
        "Ni60": 0.028,
        "Ni61": 0.0013,
        "Ni62": 0.0039,
        "Ni64": 0.0012,
        "Mo": 0.0212,
        "Cu63": 0.0006,
        "Cu65": 0.0003,
    }
    steel = mcdc.Material(
        name="Generator steel",
        density=7.954,
        mass_fractions=normalized(steel_weights),
    )
    copper = mcdc.Material(
        name="Target backing", density=8.94, mass_fractions={"Cu63": 0.69, "Cu65": 0.31}
    )
    water = mcdc.Material(
        name="Cooling water",
        density=1.0,
        mass_fractions={"H1": 0.11189, "O16": 0.88811},
    )

    # TR2 rotates the generator cross section about y. The cooling arms
    # run along the local u axis, with their centerline at y = 0.15 cm.
    u = np.array([1.0, 0.0, 1.0]) / np.sqrt(2.0)
    w = np.array([-1.0, 0.0, 1.0]) / np.sqrt(2.0)
    y = np.array([0.0, 1.0, 0.0])
    center = 0.15

    def add(name, region, material):
        cells.append(mcdc.Cell(name=name, region=region, fill=material))

    # Beam tube, backing and water jacket (cells 1-11, 18 and 50).
    rear = Surface.PlaneY(y=-13.5)
    flange = Surface.PlaneY(y=-4.0)
    jacket = Surface.PlaneY(y=-1.9)
    target = Surface.PlaneY(y=0.0)
    cap = Surface.PlaneY(y=0.1)
    channel = Surface.PlaneY(y=0.2)
    face = Surface.PlaneY(y=0.35)
    tube = Surface.CylinderY(radius=1.5)
    backing = Surface.CylinderY(radius=1.6)
    coolant = Surface.CylinderY(radius=1.7)
    casing = Surface.CylinderY(radius=1.8)
    collar = Surface.CylinderY(radius=2.4)
    center_span = +plane(u, -2) & -plane(u, 2)
    head = center_span & +plane(w, -2) & -plane(w, 2)
    slot = +plane(w, -1.9) & -plane(w, 1.9)
    add("Base plate", -housing & +base & -rear, steel)
    add("Beam tube", +rear & -target & -tube, void)
    add("Tube wall", +rear & -jacket & +tube & -casing, steel)
    add("Collar", +flange & -jacket & +casing & -collar, steel)
    add("Target backing", +jacket & -cap & -backing & (+tube | +target), copper)
    add("Water jacket", +jacket & -cap & +backing & -coolant, water)
    add("Jacket wall", +jacket & -target & +coolant & -casing, steel)
    add("Target frame", head & +target & -cap & +coolant, steel)
    add("Target channel", head & +cap & -channel & slot, water)
    add("Channel walls", head & +cap & -channel & ~slot, steel)
    add("Face plate", head & +channel & -face, steel)

    # Air around the central tube and square head.
    add(
        "Head air",
        -housing
        & center_span
        & +jacket
        & -front
        & ((-target & +casing) | (+target & (~head | +face))),
        air,
    )
    rear_span = +plane(u, -10.05) & -plane(u, 10.05)
    add(
        "Tube air",
        -housing & rear_span & +rear & -jacket & +casing & (-flange | +collar),
        air,
    )

    # Each arm transitions from a rectangular channel to a concentric pipe,
    # a square elbow, then a return line parallel to the beam tube.
    for side, axis in [("Right", u), ("Left", -u)]:
        start = plane(axis, 2)
        end = plane(axis, 6.15)
        near = plane(axis, 7.45)
        far = plane(axis, 10.05)
        bend = plane(axis, 11.45)
        taper = +start & -end

        # Interpolate the four faces from the target end to the pipe end.
        def face_plane(normal, a, b):
            slope = (b - a) / (6.15 - 2.0)
            return plane(normal - slope * axis, a - 2.0 * slope)

        def duct(low, high, half_width, half_height):
            return (
                +face_plane(y, low, center - half_height)
                & -face_plane(y, high, center + half_height)
                & +face_plane(w, -half_width, -half_height)
                & -face_plane(w, half_width, half_height)
            )

        inner = duct(0.1, 0.2, 1.9, 1.3)
        outer = duct(0.0, 0.35, 2.0, 1.4)
        add(side + " duct water", taper & inner, water)
        add(side + " duct wall", taper & outer & ~inner, steel)
        add(side + " duct air", taper & -housing & +jacket & -front & ~outer, air)

        pipe = Surface.Cylinder(point=center * y, axis=u, radius=1.75)
        core = Surface.Cylinder(point=center * y, axis=u, radius=1.13)
        sleeve = Surface.Cylinder(point=center * y, axis=u, radius=1.4)
        span = +end & -bend
        metal = -near | +far
        add(side + " pipe wall", span & metal & +core & -sleeve, steel)
        add(side + " pipe water", span & -pipe & (~metal | -core | +sleeve), water)
        add(side + " pipe air", span & -housing & +jacket & -front & +pipe, air)

        elbow_base = Surface.PlaneY(y=center - 1.45)
        elbow = (
            +bend
            & -plane(axis, 14.35)
            & +elbow_base
            & -Surface.PlaneY(y=center + 1.45)
            & +plane(w, -1.45)
            & -plane(w, 1.45)
        )
        inside = (
            -plane(axis, 14.15)
            & -Surface.PlaneY(y=center + 1.25)
            & +plane(w, -1.25)
            & -plane(w, 1.25)
        )
        add(side + " elbow water", elbow & inside, water)
        add(side + " elbow wall", elbow & ~inside, steel)

        x, z = 13.0 * axis[[0, 2]]
        line = Surface.CylinderY(center=[x, z], radius=1.4)
        thin = Surface.CylinderY(center=[x, z], radius=1.5)
        thick = Surface.CylinderY(center=[x, z], radius=2.1)
        shoulder = Surface.PlaneY(y=-8.4)
        return_pipe = +rear & -elbow_base
        envelope = (-shoulder & -thick) | (+shoulder & -thin)
        add(side + " return water", return_pipe & -line, water)
        add(side + " return wall", return_pipe & +line & envelope, steel)
        add(side + " outer air", -housing & +bend & +elbow_base & -front & ~elbow, air)
        add(
            side + " return air",
            -housing & return_pipe & ~envelope & ((+far & -jacket) | (+bend & +jacket)),
            air,
        )


# ======================================================================================
# Helpers
# ======================================================================================


def normalized(weights):
    """MCNP normalizes the relative weights on each material card."""
    total = sum(weights.values())
    return {name: weight / total for name, weight in weights.items()}


def plane(normal, distance, boundary="none"):
    """Define a plane by its (possibly unnormalized) normal and offset."""
    return Surface.Plane(
        A=normal[0], B=normal[1], C=normal[2], D=-distance, boundary_condition=boundary
    )


def hall_region(thickness, boundary):
    """TR1 rotates the experimental hall about z by 45 degrees."""
    x = np.array([1.0, -1.0, 0.0]) / np.sqrt(2.0)
    y = np.array([1.0, 1.0, 0.0]) / np.sqrt(2.0)
    return (
        +plane(x, -570 - thickness, boundary)
        & -plane(x, 570 + thickness, boundary)
        & +plane(y, -760 - thickness, boundary)
        & -plane(y, 480 + thickness, boundary)
        & +Surface.PlaneZ(z=-406 - thickness, boundary_condition=boundary)
        & -Surface.PlaneZ(z=530 + thickness, boundary_condition=boundary)
    )
