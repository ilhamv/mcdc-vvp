# Geometry

- **Experiment** — MC/DC treats the 116 SiC bricks and plugs as one continuous block around the detectors.
- **MCNP** — MC/DC retains three target layers and ends the model at vacuum boundaries. It omits the rest of the generator, the aluminum support and the concrete bunker. The cell named `Source-side air` has no material fill.
- **Experiment** — All four foil disks are 18 mm across. The 1 mm and 2 mm thicknesses represent the thicker foils and omit the separate 0.05 mm gold foil geometry.

# Material

- **Experiment** — MC/DC uses aluminum at every position. The measurements used Au, Ni, Al and Nb. The input scores neutron flux without converting it to the reaction rates calculated with MCNP response multipliers.
- **Experiment** — The SINBAD text gives 0.79 wt% Al and 0.14 wt% Fe in SiC. MC/DC follows the MCNP M5 entries of 0.079 and 0.014 wt% before normalization. The factor-of-ten discrepancy is unresolved.
- **MCNP** — MC/DC splits the elemental carbon mass between C-12 and C-13 and uses a simplified five-element steel composition for the target wall.

# Source

- **Experiment** — MC/DC prescribes D–T neutron emission in a 0.001 cm thick layer. It does not simulate the deuteron beam slowing in the target.
- **MCNP** — An equal-area square replaces the circular spot of radius 0.7 cm. MC/DC uses 19 angular intervals with a 44-point truncated Gaussian spectrum in each, approximating the benchmark source routine.
