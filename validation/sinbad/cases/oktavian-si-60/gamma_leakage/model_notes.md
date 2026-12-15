# Geometry

- **Experiment** — MC/DC places the NaI detector face at 5.8 m. It does not simulate the pulse-height response or the timing cuts used to separate photons from neutrons.
- **MCNP** — The model follows `SI63dg.i`, including the NaI collimator and the downstream neutron detector. The older `mcnp60_g.inp` uses concentric spheres.

# Material

- **Experiment** — MC/DC treats granular silicon as a homogeneous mixture of Si-28, Si-29 and Si-30. Grain boundaries, pores and trace contaminants are unresolved.
- **MCNP** — MC/DC uses isotope densities from the detailed three-dimensional deck, including manganese in the vessel steel. It expands elemental carbon and argon into isotopes. The evaluations depend on `MCDC_LIB`.

# Source

- **Experiment** — MC/DC prescribes a neutron source without the experimental pulse structure. The input stops before transport and produces no photon spectrum.
- **MCNP** — MC/DC uses the neutron deck’s tabulated energy–angle law and a square spot with the area of a 0.3 cm radius disk. `SI63dg.i` uses a custom D–T routine with a beam-width parameter of 0.7 cm.
