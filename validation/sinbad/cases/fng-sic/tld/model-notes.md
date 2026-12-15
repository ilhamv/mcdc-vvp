# Geometry

- **Experiment** — MC/DC treats the 116 SiC bricks and plugs as one continuous block around the detectors.
- **MCNP** — MC/DC retains three target layers and ends the model at vacuum boundaries. It omits the rest of the generator, the aluminum support and the concrete bunker. The cell named `Source-side air` has no material fill.
- **MCNP** — MC/DC keeps the four measured 0.32 × 0.32 × 0.09 cm chips per holder. `mcnp_tld.inp` uses a single 0.9 cm radius disk. The chip centers in MC/DC lie 0.10 cm upstream of the listed depths, which the input uses as holder centers.

# Material

- **Experiment** — MC/DC uses undoped LiF at 2.64 g/cm³ for the Mg, Cu and P doped GR-200 dosimeters. The input scores neutron flux only. The experimental dose comparison also needs neutron sensitivity and photon heating.
- **MCNP** — MC/DC uses F-19 and 7.59 atom% Li-6 in lithium. The supplied M9 card lists `19000` where fluorine is expected and uses 7.5 atom% Li-6. MC/DC uses C-12 in the holder where M10 uses elemental carbon.
- **Experiment** — The SINBAD text gives 0.79 wt% Al and 0.14 wt% Fe in SiC. MC/DC follows the MCNP M5 entries of 0.079 and 0.014 wt% before normalization. The factor-of-ten discrepancy is unresolved.
- **MCNP** — MC/DC splits the elemental carbon mass between C-12 and C-13 and uses a simplified five-element steel composition for the target wall.

# Source

- **Experiment** — MC/DC prescribes D–T neutron emission in a 0.001 cm thick layer. It does not simulate the deuteron beam slowing in the target.
- **MCNP** — An equal-area square replaces the circular spot of radius 0.7 cm. MC/DC uses 19 angular intervals with a 44-point truncated Gaussian spectrum in each, approximating the benchmark source routine.
