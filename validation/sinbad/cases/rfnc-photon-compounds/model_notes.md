# Geometry

- **Experiment** — MC/DC includes the steel delay rod but omits the concrete wall, collimator, polyethylene insert and lead shielding. Both container shells remain spherical for the hemisphere samples.
- **MCNP** — MC/DC simplifies the target tube to three layers and explicitly models a 6 cm diameter, 6 cm long stilbene crystal. The supplied water-sphere deck uses a point detector at 850 cm.

# Material

- **Experiment** — MC/DC derives uniform bulk densities from the full-shell masses and applies them to the corresponding hemispheres. The final target layer is steel in MC/DC and copper in the experiment description.
- **MCNP** — MC/DC uses copper for both container shells. The water-sphere deck uses iron. MC/DC derives the sample density from 3.6 kg of water (about 0.982 g/cm³), while the deck uses 1.0 g/cm³.

# Source

- **Experiment** — A central point represents the finite tritium-loaded zirconium target. MC/DC omits the beam energy spread and angular dependence.
- **MCNP** — The isotropic 14 MeV neutron source follows the SINBAD calculation description. The input stops before neutron-induced photons are generated, so there is no simulated photon spectrum to compare.
