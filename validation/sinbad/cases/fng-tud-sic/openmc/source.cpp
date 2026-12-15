// OpenMC selects each energy curve in proportion to its integrated angular yield.
#include <algorithm>
#include <array>
#include <cmath>
#include <memory>
#include <sstream>

#include "openmc/distribution.h"
#include "openmc/particle_data.h"
#include "openmc/random_lcg.h"
#include "openmc/source.h"

using Grid = std::array<double, 19>;

class FngSource : public openmc::Source {
public:
  FngSource(const Grid& mu, const Grid& yield, const Grid& energy)
    : polar_(mu.data(), yield.data(), mu.size(), openmc::Interpolation::lin_lin),
      energy_(energy)
  {}

  double strength() const override { return polar_.integral(); }

  openmc::SourceSite sample(uint64_t* seed) const override
  {
    const auto [mu, weight] = polar_.sample(seed);
    const double phi = 2.0 * openmc::PI * openmc::prn(seed);
    const double radial = std::sqrt(std::max(0.0, 1.0 - mu * mu));

    // Interpolate energy along the selected curve at the sampled polar cosine.
    const auto& grid = polar_.x();
    const auto high = std::lower_bound(grid.begin() + 1, grid.end() - 1, mu);
    const auto i = high - grid.begin() - 1;
    const double f = (mu - grid[i]) / (grid[i + 1] - grid[i]);

    openmc::SourceSite site;
    site.particle = openmc::ParticleType::neutron();
    site.wgt = weight;
    site.r = {0.0, 0.001, 0.0};
    site.u = {radial * std::cos(phi), mu, radial * std::sin(phi)};
    site.E = energy_[i] + f * (energy_[i + 1] - energy_[i]);
    return site;
  }

private:
  openmc::Tabular polar_;
  Grid energy_;
};

extern "C" std::unique_ptr<openmc::Source> openmc_create_source(std::string parameters)
{
  std::istringstream input(parameters);
  Grid mu, yield, energy;
  for (std::size_t i = 0; i < mu.size(); ++i)
    input >> mu[i] >> yield[i] >> energy[i];
  return std::make_unique<FngSource>(mu, yield, energy);
}
