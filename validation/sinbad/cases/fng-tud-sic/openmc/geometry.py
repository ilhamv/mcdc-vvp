"""OpenMC geometry and materials for one detector in the FNG/TUD SiC assembly."""

import numpy as np
import openmc


def build_geometry(depth):
    cells = []
    air = air_material("Air", 4.614e-5 * 0.788903, 4.614e-5 * 0.211097)
    aluminum = material("Aluminum support", 0.7, {"Al27": 1.0})
    concrete_weights = {
        "H1": 0.005358,
        "O16": 0.474193,
        "Na23": 0.016312,
        "Al27": 0.043491,
        "Si28": 0.299658,
        "K": 0.018031,
        "Fe56": 0.04,
    }
    concrete = material(
        name="Hall concrete",
        density=2.6,
        mass_fractions=concrete_weights,
    )

    # The generator and assembly share the air-filled box inside the hall.
    front = openmc.YPlane(y0=5.3)
    back = openmc.YPlane(y0=76.42)
    base = openmc.YPlane(y0=-14.1)
    bottom = openmc.ZPlane(z0=-22.86)
    top = openmc.ZPlane(z0=22.86)
    sides = +openmc.XPlane(x0=-22.86) & -openmc.XPlane(x0=22.86)
    block = sides & +bottom & -top & +front & -back
    detector, guide = add_assembly(cells, block, top, 5.3 + depth)

    housing = openmc.YCylinder(r=17.7)
    add_generator(cells, base, front, housing, air)

    # The reduced-density aluminum stand spans the full width of the box.
    width = +openmc.XPlane(x0=-50.0) & -openmc.XPlane(x0=50.0)
    floor = openmc.ZPlane(z0=-50.0)
    ceiling = openmc.ZPlane(z0=50.0)
    box = width & +floor & -ceiling & +base & -back
    stand = width & +floor & -bottom & +front & -back
    generator = -housing & +base & -front
    cells.append(openmc.Cell(name="Support", region=stand, fill=aluminum))
    # The light guide passes through the air box and ends in the hall.
    ambient = box & ~stand & ~block & ~generator & ~guide
    cells.append(openmc.Cell(name="Ambient air", region=ambient, fill=air))

    # The hall outside the air box is void, enclosed by 50 cm of concrete.
    hall = hall_region(0.0, "transmission")
    outside = hall_region(50.0, "vacuum")
    cells.append(
        openmc.Cell(name="Hall interior", region=hall & ~box & ~guide, fill=None)
    )
    cells.append(openmc.Cell(name="Hall walls", region=outside & ~hall, fill=concrete))

    return openmc.Geometry(cells, merge_surfaces=True), detector


# ======================================================================================
# SiC assembly and detector
# ======================================================================================


def add_assembly(cells, block, top, detector_y):
    """Only the selected detector position displaces SiC."""
    sic = material(
        name="SiC assembly",
        density=3.158,
        mass_fractions={
            "Si": 0.68889,
            "C": 0.30828,
            "B": 0.00190,
            "Al27": 0.00079,
            "Fe": 0.00014,
        },
    )
    detector_clearance_air = air_material(
        "Detector-clearance air", 3.969077e-5, 1.062057e-5
    )

    # Convert the reported atom fractions to mass fractions using molar masses
    # in g/mol, preserving the bulk densities of the scintillator and guide.
    h1_mass = 1.007825
    carbon_mass = 12.011
    ne213 = material(
        name="NE213 active scintillator",
        density=0.874,
        mass_fractions={"H1": 0.548 * h1_mass, "C": 0.452 * carbon_mass},
    )
    polyethylene = material(
        name="Polyethylene light guide",
        density=0.940,
        mass_fractions={"H1": 0.667 * h1_mass, "C": 0.333 * carbon_mass},
    )

    # Move the detector and its bore together for P1 through P4.
    active = openmc.ZCylinder(y0=detector_y, r=1.91)
    bore = openmc.ZCylinder(y0=detector_y, r=2.5)
    half_height = 1.91
    lower = openmc.ZPlane(z0=-half_height)
    upper = openmc.ZPlane(z0=half_height)
    opening = -bore & +lower & -top
    # The light guide keeps the scintillator radius over its full 50 cm length.
    guide_end = openmc.ZPlane(z0=half_height + 50.0)
    guide = -active & +upper & -guide_end
    detector = openmc.Cell(
        name="NE213 active volume", region=-active & +lower & -upper, fill=ne213
    )
    cells.extend(
        [
            detector,
            openmc.Cell(name="SiC block", region=block & ~opening, fill=sic),
            openmc.Cell(name="Light guide", region=guide, fill=polyethylene),
            openmc.Cell(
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


def add_generator(cells, base, front, housing, air):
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
    steel = material(
        name="Generator steel",
        density=7.954,
        mass_fractions=steel_weights,
    )
    copper = material(
        name="Target backing", density=8.94, mass_fractions={"Cu63": 0.69, "Cu65": 0.31}
    )
    water = material(
        name="Cooling water",
        density=1.0,
        mass_fractions={"H1": 0.11189, "O16": 0.88811},
    )

    # The cooling arms run along the diagonal u axis at y = 0.15 cm.
    u = np.array([1.0, 0.0, 1.0]) / np.sqrt(2.0)
    w = np.array([-1.0, 0.0, 1.0]) / np.sqrt(2.0)
    y = np.array([0.0, 1.0, 0.0])
    center = 0.15

    def add(name, region, material):
        cells.append(openmc.Cell(name=name, region=region, fill=material))

    # Beam tube, backing and water jacket.
    rear = openmc.YPlane(y0=-13.5)
    flange = openmc.YPlane(y0=-4.0)
    jacket = openmc.YPlane(y0=-1.9)
    target = openmc.YPlane(y0=0.0)
    cap = openmc.YPlane(y0=0.1)
    channel = openmc.YPlane(y0=0.2)
    face = openmc.YPlane(y0=0.35)
    tube = openmc.YCylinder(r=1.5)
    backing = openmc.YCylinder(r=1.6)
    coolant = openmc.YCylinder(r=1.7)
    casing = openmc.YCylinder(r=1.8)
    collar = openmc.YCylinder(r=2.4)
    center_span = +plane(u, -2) & -plane(u, 2)
    head = center_span & +plane(w, -2) & -plane(w, 2)
    slot = +plane(w, -1.9) & -plane(w, 1.9)
    add("Base plate", -housing & +base & -rear, steel)
    add("Beam tube", +rear & -target & -tube, None)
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

        pipe = openmc.Cylinder(y0=center, dx=u[0], dz=u[2], r=1.75)
        core = openmc.Cylinder(y0=center, dx=u[0], dz=u[2], r=1.13)
        sleeve = openmc.Cylinder(y0=center, dx=u[0], dz=u[2], r=1.4)
        span = +end & -bend
        metal = -near | +far
        add(side + " pipe wall", span & metal & +core & -sleeve, steel)
        add(side + " pipe water", span & -pipe & (~metal | -core | +sleeve), water)
        add(side + " pipe air", span & -housing & +jacket & -front & +pipe, air)

        elbow_base = openmc.YPlane(y0=center - 1.45)
        elbow = (
            +bend
            & -plane(axis, 14.35)
            & +elbow_base
            & -openmc.YPlane(y0=center + 1.45)
            & +plane(w, -1.45)
            & -plane(w, 1.45)
        )
        inside = (
            -plane(axis, 14.15)
            & -openmc.YPlane(y0=center + 1.25)
            & +plane(w, -1.25)
            & -plane(w, 1.25)
        )
        add(side + " elbow water", elbow & inside, water)
        add(side + " elbow wall", elbow & ~inside, steel)

        x, z = 13.0 * axis[[0, 2]]
        line = openmc.YCylinder(x0=x, z0=z, r=1.4)
        thin = openmc.YCylinder(x0=x, z0=z, r=1.5)
        thick = openmc.YCylinder(x0=x, z0=z, r=2.1)
        shoulder = openmc.YPlane(y0=-8.4)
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


def air_material(name, nitrogen, oxygen):
    air = openmc.Material(name=name, temperature=293.6)
    air.set_density("sum")
    air.add_nuclide("N14", nitrogen)
    air.add_nuclide("O16", oxygen)
    return air


def material(name, density, mass_fractions):
    # Use the same natural atom fractions as MC/DC. OpenMC requires all
    # entries in a material to use the same basis, here mass fractions.
    mat = openmc.Material(name=name, temperature=293.6)
    mat.set_density("g/cm3", density)
    for species, fraction in mass_fractions.items():
        if species in ABUNDANCE:
            isotopes = ABUNDANCE[species]
            masses = {n: x * openmc.data.atomic_mass(n) for n, x in isotopes.items()}
            total = sum(masses.values())
            for nuclide, mass in masses.items():
                mat.add_nuclide(nuclide, fraction * mass / total, "wo")
        else:
            mat.add_nuclide(species, fraction, "wo")
    return mat


def plane(normal, distance, boundary="transmission"):
    return openmc.Plane(
        a=normal[0], b=normal[1], c=normal[2], d=distance, boundary_type=boundary
    )


def hall_region(thickness, boundary):
    """The experimental hall is rotated 45 degrees about z."""
    x = np.array([1.0, -1.0, 0.0]) / np.sqrt(2.0)
    y = np.array([1.0, 1.0, 0.0]) / np.sqrt(2.0)
    return (
        +plane(x, -570 - thickness, boundary)
        & -plane(x, 570 + thickness, boundary)
        & +plane(y, -760 - thickness, boundary)
        & -plane(y, 480 + thickness, boundary)
        & +openmc.ZPlane(z0=-406 - thickness, boundary_type=boundary)
        & -openmc.ZPlane(z0=530 + thickness, boundary_type=boundary)
    )


# Isotopic abundances by atom (%) used for the natural elements.
ABUNDANCE = {
    "B": {"B10": 19.65, "B11": 80.35},
    "C": {"C12": 98.94, "C13": 1.06},
    "Si": {"Si28": 92.2545, "Si29": 4.672, "Si30": 3.0735},
    "K": {"K39": 93.2581, "K40": 0.0117, "K41": 6.7302},
    "Fe": {"Fe54": 5.845, "Fe56": 91.754, "Fe57": 2.119, "Fe58": 0.282},
    "Mo": {
        "Mo92": 14.649,
        "Mo94": 9.187,
        "Mo95": 15.873,
        "Mo96": 16.673,
        "Mo97": 9.582,
        "Mo98": 24.292,
        "Mo100": 9.744,
    },
}
