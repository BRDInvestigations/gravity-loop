# The Screened 3D Cored Sphere Echo Theory
*(Living Research Proposal and Evidence Summary, updated 28 November 2026, 17:26 UTC)*

## 1. Plain English Overview

For nearly a century, astronomers have noticed that spiral galaxies spin faster at their outer edges than Newton's law of gravity predicts from their visible stars and gas alone. Under standard cosmology, every galaxy sits inside a vast, invisible halo of dark matter particles that supplies the missing inward pull.

On galactic scales, however, particle dark matter behaves awkwardly. Decades of underground detectors and collider searches have yet to identify a dark matter particle, while the extra gravitational pull inside galaxies obeys a remarkably tight rule set solely by the visible atomic matter. If galaxies grew through chaotic mergers inside independent clouds of dark particles, it is hard to see why the unseen mass would stay locked so faithfully to ordinary stars and gas across tiny dwarfs and giant spirals alike.

This research programme tests a different idea. Instead of adding invisible particles, we test whether gravity itself grows stronger when accelerations become extraordinarily weak. We model that extra pull as a gravitational echo produced by ordinary matter arranged in a three dimensional cored sphere, paired with a screening switch that turns the extra gravity off completely in dense places such as our Solar System. Crucially, the programme fixes one universal set of constants across every astronomical object we test, with zero tuning from galaxy to galaxy.

## 2. How the Gravity Law and Relativistic Action Work

Version 6.1 of our engine combines five physical pieces so that one coherent framework can be tested against galaxy rotation, bent starlight, Solar System tracking, and the early universe.

The first piece is ordinary atomic mass. We compute standard Newtonian gravity directly from the stars and neutral hydrogen gas measured by telescopes. To convert starlight into stellar mass without adjusting each galaxy by hand, the model applies two fixed mass to light ratios, $y_{\text{disk}} = 0.435$ for younger star forming spiral discs and $y_{\text{ETG}} = 0.854$ for older elliptical and spheroidal galaxies.

The second piece is the three dimensional cored sphere geometry. Whenever the ordinary Newtonian acceleration $g_{\text{bar}}$ drops near or below a universal acceleration scale $g_\dagger = 1.28825 \times 10^{-10}\text{ m/s}^2$, an extra gravitational boost builds across a cored sphere of core radius $R_c$. Two universal shape constants, $\kappa = 0.5492$ and $\beta = -0.0366$, govern this echo term, which extends to a macro boundary at $R_{\text{macro}} = 200.0\text{ kpc}$ with a cluster scale multiplier currently held at $1.0$.

The third piece is Solar System screening. Near planets, moons, and spacecraft, ordinary gravity is millions of times stronger than $g_\dagger$. An exponential screening switch $\exp(-g_{\text{bar}} / g_{\text{screen}})$, set by the threshold $g_{\text{screen}} = 9.625 \times 10^{-10}\text{ m/s}^2$, smoothly drives the echo term to zero in high acceleration regions. That keeps planetary orbits around the Sun indistinguishable from General Relativity.

In weak gravitational fields, the predicted circular speed $V_{\text{tot}}(R)$ at radius $R$ adds the screened echo to the ordinary baryonic speed $V_{\text{bar}}(R)$:

$$V_{\text{tot}}^2(R) = V_{\text{bar}}^2(R) + V_{\text{echo}}^2(R, g_\dagger, \kappa, \beta, R_c, R_{\text{macro}}) \exp\!\left(-\frac{g_{\text{bar}}(R)}{g_{\text{screen}}}\right)$$

The fourth piece is two dimensional Abel gravitational lensing projection. Telescopes observe light bent through a galaxy projected flat onto the sky rather than in three dimensions. Our solver therefore integrates the three dimensional cored sphere density along the line of sight into a two dimensional cylinder using a Stieltjes Abel projection. At the same time, the underlying metric theory preserves the post Newtonian parameter $\gamma = 1$, ensuring that bent light rays and orbiting stars respond to the same gravitational potential.

The fifth piece is a relativistic scalar vector framework containing a dust like mode for the early universe. To describe gravitational waves and the Cosmic Microwave Background without dark matter particles, we embed the screened echo inside an action modelled on Aether Scalar Tensor gravity:

$$S = \int d^4x \sqrt{-g} \left[ \frac{R}{16\pi G} + \frac{1}{16\pi G} F(Q, Y) \exp\!\left(-\frac{|\nabla \Phi|}{g_{\text{screen}}}\right) + \lambda(A_\mu A^\mu + 1) + \mathcal{L}_{\text{matter}} \right]$$

In everyday terms, the unit timelike vector field $A_\mu$ forces gravitational waves to travel strictly at the speed of light, matching the binary neutron star merger GW170817 limit ($|c_T / c - 1| < 10^{-15}$), while keeping $\gamma = 1$ for light bending. Within this sector, a quadratic dust like term $K_2(Q - Q_0)^2$ weighted by $\kappa_{\text{cmb,dust}} = 5.364$ mimics the clustering of pressureless matter during the acoustic oscillations of the early universe.

## 3. Five Pillar Evidence and Numerical Proof So Far

Every proposed change to the equation must pass a live automated Python verification suite spanning five physical pillars before it can enter the baseline. Because no object by object tuning is allowed, improving one regime cannot come at the cost of breaking another.

| Benchmark or Regime | Sample Size | Key Result | Current Status |
| :--- | :--- | :--- | :--- |
| SPARC spiral galaxies | 175 galaxies | 22.29 km/s RMSE in five fold cross validation | Accepted baseline |
| Early type galaxies | LOOCV calibration | 50.48 km/s RMSE with mass to light ratio 0.854 | Accepted baseline |
| LITTLE THINGS dwarfs | 15 inclined galaxies | 14.96 km/s RMSE | Passing live gate |
| AWES 568 HI survey | 289 clean galaxies | 95.16% pass rate, 5.54 km/s overshoot RMSE | Passing live gate |
| SLACS strong lensing | 70 Abel lenses, 85 SLACS X check | 0.20 dex RMSE via 2D Abel projection, 25% to 40% excess near $g_{\text{screen}}$ | Passing live gate |
| Solar System Saturn check | Cassini and 2026 DE440 | Quadrupole bound safe by a factor of 67,137.7 | Passing live gate |
| CMB acoustic peak ODE test | 75 mode linear solver | Peak ratios $R_{12} = 1.701$ and $R_{32} = 1.496$ (above 1.05 gate) | Passing live ODE gate |
| Galaxy clusters | 306 X ray clusters, 120 Planck ESZ | Median obs/pred mass ratio 1.751, 0.252 dex RMSE at boost 1.0 | Failing live gate |

On galactic scales, five fold cross validation on the 175 SPARC spirals anchors the core law, while leave one out cross validation on early type galaxies establishes the higher mass to light ratio of $0.854$ for older stellar populations. Earlier in the programme, we tested scaling stellar mass to light ratios linearly with gas metallicity on the THINGS galaxy sample, which worsened out of sample errors by 4.96 km/s and was rejected. On independent kinematic checks, the frozen equation matches 15 inclined LITTLE THINGS dwarf galaxies to 14.96 km/s and passes 95.16% of 289 clean spirals from the 568 galaxy AWES HI survey with an overshoot error of 5.54 km/s.

In gravitational lensing, the two dimensional Stieltjes Abel projection reaches a 0.20 dex root mean square error across 70 SLACS strong lenses with $\gamma = 1$. That aligns with our check across 85 SLACS X lenses, where typical Einstein radii sit close to $g_{\text{screen}}$, suppressing the echo and leaving an apparent 25% to 40% mass excess that sits comfortably within normal stellar population uncertainty. Meanwhile, exponential screening keeps any anomalous quadrupole perturbation at Saturn 67,137.7 times below Cassini and 2026 DE440 limits ($|Q_2| \ll 1.6 \times 10^{-27}\text{ s}^{-2}$), well above our safety threshold of 100.

In cosmology, our 75 mode conformal Newtonian ODE integrator tracks the acoustic oscillations of the Cosmic Microwave Background using the scalar vector dust sector. It yields a first to second peak ratio of $R_{12} = 1.701$ and a third to second peak ratio of $R_{32} = 1.496$, passing our 1.05 third peak gate without cold dark matter particles.

The clear failure in the current ledger sits on the scale of galaxy clusters. Across our 306 cluster X ray benchmark, holding the cluster scale boost at $1.0$ leaves a median observed to predicted mass ratio of $1.751$ and an error of $0.252$ dex. A newly wired diagnostic across 120 Planck ESZ clusters with a mean gas fraction of $0.137$ echoes that cosmic baryon shortfall. The equation works cleanly across galaxies, strong lenses, the Solar System, and the linear CMB acoustic peaks, yet still underpredicts gravitating mass inside hot galaxy clusters.

## 4. Latest Autonomous Discoveries and Self Improving Updates

Across the latest autonomous research cycles, from Cycle 52 through Cycle 57, the system held the version 6.1 baseline steady rather than tweaking universal parameters on incomplete data.

Cycle 52 examined recent screened modified gravity papers, including SDSS IV MaNGA bounds limiting differential fifth forces between stars and gas to less than 10%, alongside dwarf stellar evolution bounds on chameleon theories. Because our framework couples ordinary matter universally to the metric $g_{\mu\nu}$ and screens via acceleration gradients rather than scalar thin shells, it avoids differential fifth forces and stellar interior anomalies while preserving $\gamma = 1$.

Cycles 53 and 57 inspected new HI surveys, a 269 galaxy dynamical catalogue and a 70 galaxy Green Bank Telescope study of ultra diffuse and dwarf systems. In the first catalogue, asymptotic velocities for galaxies such as UGC 1281 and NGC 3893 tracked the baseline $g_\dagger$ scaling closely, while compact or inner core systems illustrated standard Newtonian inner profiles and cored sphere damping. However, both catalogues only reported integrated line widths rather than radially resolved rotation curves, so neither could constrain the core radius $R_c$ without overfitting. Cycle 54 similarly inspected the SNELLS strong lensing sample, which supplied 3,000 rows of optical spectra for only 3 lenses and lacked source redshifts needed for our 2D Abel projection.

Cycles 55 and 56 focused directly on the open galaxy cluster deficit. Cycle 55 analysed 63 HIFLUGCS clusters and found a roughly 19% temperature calibration gap between Chandra (median $4.930\text{ keV}$) and XMM Newton (median $4.130\text{ keV}$), showing that instrumental X ray calibration affects inferred hydrostatic masses, though the table itself lacked gas and total mass columns. Cycle 56 reviewed X COP cluster papers, which establish hydrostatic mass accuracy to within 3% statistical and 5% systematic uncertainty at $R_{500}$, with non thermal pressure support contributing only around 6% to 10%. That result is important because it rules out turbulence or measurement bias as the main excuse for our $1.751$ times cluster mass shortfall.

Alongside the scientific cycles, the autonomous code architect completed a clean infrastructure upgrade on 28 November 2026 at 16:57 UTC. First, it removed redundant fallback queries across slower VizieR mirrors once a healthy primary mirror responds, eliminating repeated network timeouts. Second, it tightened the lensing column filter so that one dimensional spectroscopic tables are rejected early unless explicit lensing geometry is present. Third, it wired the 120 cluster Planck ESZ gas fraction sample into the benchmark script as a non blocking cosmic baryon diagnostic, and improved keyword rotation during target discovery. All six automated checks covering code syntax, security, URLs, Abel lensing, the CMB ODE solver, and LaTeX JSON integrity passed cleanly.

## 5. Remaining Steps Toward Textbook Readiness

Two major gaps separate the current engine from textbook readiness, and both are clearly defined.

First, we need to resolve the galaxy cluster mass shortfall without breaking galaxies or lensing. To test whether a genuine megaparsec scale echo boost or radial macro transition $f_{\text{macro}}(R)$ around $R_{\text{macro}} = 200.0\text{ kpc}$ operates in rich clusters, the discovery loop is now targeting matched radial X ray hydrostatic and weak lensing profiles from surveys such as X COP, REXCESS, and Lovisari, alongside BELLS and SL2S Einstein radius tables. Any proposed cluster boost will only enter the baseline if it passes out of sample across clusters while leaving all galactic, lensing, and Solar System gates intact.

Second, our early universe verification must move beyond a 75 mode linear ODE integrator. While the quadratic scalar vector dust sector reproduces the first three CMB acoustic peak ratios in our Python solver, a full peer reviewed Boltzmann code such as CLASS or CAMB is still required to test the high multipole Silk damping tail, CMB polarisation spectra, and the late time matter power spectrum against Planck observations. Until both the radial cluster tests and full Boltzmann verification are complete, we continue to report the cluster gate honestly as open while keeping our universal parameters locked against overfitting.
