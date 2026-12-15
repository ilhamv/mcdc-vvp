# Geometry

- **Experiment** — MC/DC models the NE-218 detector at 55° and about 11 m. It scores cell-averaged flux and converts it to leakage over 3.0288–13.574 MeV without simulating the time-of-flight response.
- **MCNP** — MC/DC follows the three-dimensional `SI63dn.i` layout with beam duct, collimators and detector. The older `mcnp60_n.inp` uses concentric spheres and a surface tally.

# Material

- **Experiment** — MC/DC treats granular silicon as a homogeneous mixture of Si-28, Si-29 and Si-30. Grain boundaries, pores and trace contaminants are unresolved.
- **MCNP** — MC/DC uses isotope densities from the detailed three-dimensional deck, including manganese in the vessel steel. It expands elemental carbon and argon into isotopes. The evaluations depend on `MCDC_LIB`.

# Source

- **Experiment** — MC/DC samples correlated neutron energy and angle directly. The experimental description also gives an isotropic approximation based on the measured spectrum.
- **MCNP** — MC/DC retains the `SI63dn.i` angular yield and energy relation. Its square source has the area of the 0.3 cm radius disk but spans the 0.0011 cm target thickness instead of a single plane.
