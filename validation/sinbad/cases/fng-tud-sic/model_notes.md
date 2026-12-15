# Geometry

- **Experiment**
  - MC/DC treats the SiC bricks as a continuous block and omits the photomultiplier.
  - MC/DC uses the full 50 cm light guide reported in EFF-DOC-822, Section 2. We assume the guide keeps the same 1.91 cm radius and polyethylene composition outside the block.
- **MCNP**
  - The extra digits in the dimensions come from the supplied `mcnp.inp` surface cards. Surfaces 92–95 and 101/120 define a 45.72 × 45.72 × 71.12 cm block. Surfaces 497–499 define an active cylinder 3.82 cm in diameter and height. These values round to the reported 45.7 × 45.7 × 71.1 cm and 3.8 cm.
  - The deck ends the guide at the block surface, 20.95 cm from the scintillator. MC/DC extends it another 29.05 cm to z = 51.91 cm.
  - The [shared geometry](geometry.py) follows the supplied P1 deck. For P2–P4, the detector and bore move together as specified in `tudsic-c.md`. The other positions contain SiC in each run.
  - MC/DC merges adjacent cells of the same material across tally and importance boundaries.

# Material

- **Experiment**
  - MC/DC uses the SiC density of 3.158 g/cm³ reported in the SINBAD abstract and the activation benchmark for the same block. The spectral experiment description and EFF-DOC-822 report 3.185 g/cm³.
  - MC/DC uses the elemental mass fractions from EFF-DOC-822, Section 2, with natural isotopic abundances. It assumes uniform boron at 0.19 wt%. SINBAD flags uncertainty in both the concentration and spatial distribution of boron.
  - NE213 uses 0.874 g/cm³ and 54.8% H and 45.2% C by atom, consistent with the reported composition.
- **MCNP**
  - In SiC, M5 uses Si-28 alone and implies about 0.057 wt% boron. MC/DC includes Si-29 and Si-30 and uses the reported 0.19 wt% boron.
  - Both models use natural carbon in SiC. MC/DC also uses natural carbon in NE213, the polyethylene light guide and generator steel, where M7, M9 and M1 specify C-12.

# Source

- **Experiment**
  - A point source at y = 0.001 cm represents neutron emission from the Ti–T target. The experiment measured the source strength. The angular yields and energy spectra in SINBAD Tables 1 and 2 were calculated.
- **MCNP**
  - MC/DC samples the [tabulated source](source.py). The original MCNP-4C calculation used a custom routine that modeled deuteron transport in the target.
  - At each of the 19 angles, MC/DC treats the 44 Table 2 yields as discrete weights and normalizes them to sum to one. Between angles, it linearly interpolates each row’s energy and joint yield in polar cosine. The joint yield is the Table 1 intensity times the normalized row weight.
