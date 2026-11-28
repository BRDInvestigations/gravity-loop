# The Screened 3D Cored Sphere Echo Theory
*(Living Research Proposal and Evidence Summary, updated 28 November 2026, 09:25 UTC)*

## 1. Plain English Overview

For nearly a century, astronomers have wrestled with a puzzle in how galaxies spin. Stars and hydrogen gas near the outer edges of spiral galaxies move far faster than ordinary Newtonian gravity from visible matter can sustain. To stop those outer stars from flying off into space, the standard cosmological picture surrounds every galaxy with a vast, invisible halo of dark matter.

On galaxy scales, however, dark matter halos feel clumsy. Decades of underground detectors and particle colliders have found no dark matter particle, yet every invisible halo appears to obey a strict mathematical rule dictated solely by the visible stars and gas. If dark matter were an independent cloud of particles shaped by chaotic mergers, it would have no obvious reason to stay locked so tightly to ordinary atomic matter in galaxy after galaxy.

This research programme tests an alternative explanation. Instead of adding invisible particles, we examine whether gravity itself gains an extra pull when accelerations become extraordinarily weak. We model that extra pull as a gravitational echo sourced by visible stars and gas spread across a three dimensional cored sphere, paired with a screening switch that turns the extra gravity completely off in dense environments such as our Solar System. One fixed set of universal constants is locked down across every object we test, refusing to tune parameters galaxy by galaxy.

## 2. How the Gravity Law Works

Our model combines three physical pieces to predict how fast stars and gas should orbit at any distance from a galaxy centre.

First comes ordinary atomic mass. We calculate the Newtonian gravitational pull from the stars and hydrogen gas that telescopes directly observe. To convert starlight into stellar mass without adjusting each galaxy individually, the model uses two fixed mass to light ratios, $y_{\text{disk}} = 0.435$ for younger star forming spiral discs and $y_{\text{ETG}} = 0.854$ for older elliptical and spheroidal galaxies.

Second is the three dimensional cored sphere echo. Whenever the ordinary Newtonian acceleration $g_{\text{bar}}$ drops near or below a universal threshold $g_\dagger = 1.28825 \times 10^{-10}\text{ m/s}^2$, an extra gravitational boost builds up across a cored sphere geometry of core radius $R_c$. This echo term is controlled by two universal shape parameters, $\kappa = 0.5492$ and $\beta = -0.0366$, and extends out to a macro boundary at $R_{\text{macro}} = 200.0\text{ kpc}$ with a cluster scale multiplier currently held at $1.0$.

Third is Solar System screening. Near stars, planets, and spacecraft, ordinary gravity is millions of times stronger than $g_\dagger$. An exponential screening factor $\exp(-g_{\text{bar}} / g_{\text{screen}})$, governed by the threshold $g_{\text{screen}} = 9.625 \times 10^{-10}\text{ m/s}^2$, smoothly suppresses the echo term to zero in high acceleration regions. That keeps planetary orbits around the Sun indistinguishable from standard General Relativity.

Written structurally, the predicted circular speed $V_{\text{tot}}(R)$ at radius $R$ follows from the ordinary baryonic speed $V_{\text{bar}}(R)$ plus the screened echo contribution:

$$V_{\text{tot}}^2(R) = V_{\text{bar}}^2(R) + V_{\text{echo}}^2(R, g_\dagger, \kappa, \beta, R_c, R_{\text{macro}}) \exp\!\left(-\frac{g_{\text{bar}}(R)}{g_{\text{screen}}}\right)$$

A galaxy rotation formula on its own cannot describe how light bends around massive galaxies or how ripples in spacetime travel across the universe. Alongside the galaxy law, we are developing a relativistic scalar vector action inspired by Aether Scalar Tensor gravity:

$$S = \int d^4x \sqrt{-g} \left[ \frac{R}{16\pi G} + \frac{1}{16\pi G} F(Q, Y) \exp\!\left(-\frac{|\nabla \Phi|}{g_{\text{screen}}}\right) + \lambda(A_\mu A^\mu + 1) + \mathcal{L}_{\text{matter}} \right]$$

In plain terms, adding the unit timelike vector field $A_\mu$ guarantees that bent starlight and orbiting stars respond to the exact same gravitational potential, preserving the post Newtonian lensing parameter $\gamma = 1$. At the same time, gravitational waves travel strictly at the speed of light, matching the binary neutron star observation GW170817.

## 3. Evidence and Proof So Far

Every proposed change to the equation must clear an automated Python safety gate before it can be accepted. The current frozen baseline, version 1.0, holds across our galaxy calibration sets and independent dynamical benchmarks, though massive galaxy clusters remain an unsolved challenge.

| Benchmark or Regime | Sample Size | Key Result | Current Status |
| :--- | :--- | :--- | :--- |
| SPARC spiral galaxies | 175 galaxies | 22.29 km/s RMSE in five fold cross validation | Accepted baseline |
| Early type galaxies | LOOCV calibration | 50.48 km/s RMSE with mass to light ratio 0.854 | Accepted baseline |
| LITTLE THINGS dwarfs | 15 inclined galaxies | 14.96 km/s RMSE | Passing live gate |
| AWES HI survey | 289 of 568 galaxies | 95.16% pass rate, 5.54 km/s overshoot RMSE | Passing live gate |
| Solar System Saturn bound | Cassini and DE440 | Quadrupole bound safe by a factor of 67,138 | Passing live gate |
| Strong gravitational lensing | 85 SLACS X lenses | Screening at 4.07 kpc gives 25% to 40% excess | Consistent with Chabrier bounds |
| Waves and relativity checks | GW170817 and arXiv | Tensor speed matches light, $\gamma = 1$ held | Action unchanged |
| Galaxy clusters | SDSS, LC2, WINGS, eFEDS | SDSS M/L near 235 vs mild baseline boost | Open tension |

The SPARC sample establishes the core behaviour of spiral discs across five fold cross validation, while leave one out cross validation on early type galaxies supports the higher mass to light ratio of $0.854$ for older stellar populations. On independent tests, the frozen equation predicts the flat outer speeds of 15 inclined LITTLE THINGS dwarf galaxies to within 14.96 km/s and passes 95.16% of 289 galaxies drawn from the 568 galaxy AWES HI survey, with an overshoot error of just 5.54 km/s. Earlier in the programme, we tested whether adjusting mass to light ratios linearly with gas metallicity improved THINGS galaxy predictions, but out of sample errors worsened by 4.96 km/s and that idea was rejected.

In the Solar System, exponential screening keeps the anomalous quadrupole moment at Saturn 67,138 times below the tightest Cassini and DE440 tracking limits. On galactic scales, a quantitative check against 85 SLACS X strong gravitational lenses shows that at the median Einstein radius of 4.07 kpc, the ordinary Newtonian acceleration sits near $9.7 \times 10^{-10}\text{ m/s}^2$, right at our screening threshold $g_{\text{screen}}$. As a result, exponential screening reduces the echo term to roughly 36 per cent of its unscreened value and predicts a modest apparent mass excess of 25 to 40 per cent above a Chabrier stellar population, sitting comfortably within normal stellar initial mass uncertainties.

On the theoretical side, our relativistic action honours the GW170817 gravitational wave speed bound and maintains $\gamma = 1$ for lensing, which recent arXiv reviews of classical TeVeS and dark electromagnetism models fail to achieve simultaneously. Where the model clearly struggles is in massive galaxy clusters, where stacked SDSS weak lensing points to median mass to light ratios near 235, far higher than our current baseline produces.

## 4. What Changed and Latest Progress

Across 26 analysed cycles, with the automated discovery loop now reaching Cycle 31 on 28 November 2026, version 1.0 of the equation has remained completely unchanged. Every live Python benchmark gate stayed green, and no proposed amendment earned an upgrade. Rather than forcing speculative changes onto incomplete catalogues, the pipeline held the baseline firm across every recent test.

Cycles 26 and 27 turned to massive galaxy clusters and exposed a recurring data bottleneck. Cycle 26 ingested the LC2 weak lensing compilation covering 876 cluster mass reconstructions, with a median total mass near $4.76 \times 10^{14}$ solar masses, alongside a minor column shift anomaly in its small substructure table. Cycle 27 then examined the WINGS and OmegaWINGS spectrophotometric catalogue covering 76 clusters and 4,572 member and field galaxies. Both catalogues were logged as metadata only because neither supplied X ray gas mass profiles or electron density profiles. Since hot intracluster gas holds roughly 85 to 90 per cent of all ordinary atomic matter inside a cluster, testing our equation without independent gas profiles would force us to borrow standard dark matter scaling relations, which would make the test circular.

Cycle 29 examined the GHASP Fabry Perot H alpha survey, which offers 3,000 radial velocity measurements across 203 spiral and irregular galaxies. Again, the catalogue lists measured rotation speeds without paired gas and stellar mass decompositions, so the pipeline refused to invent free mass to light fits and left the baseline untouched. By contrast, Cycle 30 analysed the SLACS X strong lensing catalogue, which did include stellar population masses for 85 elliptical lenses. Evaluating the frozen equation at the median Einstein aperture confirmed that Solar System screening naturally carries over to suppress the echo inside dense elliptical galaxy cores.

Finally, Cycles 28 and 31 reviewed theoretical arXiv literature covering classical TeVeS quasar lensing time delays, a dark electromagnetism mechanism, and qualitative modified inertia thought experiments. While the quasar lensing study confirmed that relativistic scalar vector metrics can describe strong lensing time delays without dark matter, classical TeVeS violates the GW170817 gravitational wave speed limit through its disformal coupling. Neither of the remaining papers offered a Solar System safe screening mechanism or quantitative rotation curve and cosmological predictions, so both our equation and relativistic action stayed frozen.

## 5. Open Questions and Next Steps

Three major challenges remain open before the Screened 3D Cored Sphere Echo Theory can be treated as a complete alternative to dark matter.

First, galaxy clusters remain unresolved. Even though recent cluster catalogues lacked gas profiles, earlier SDSS lensing data showed that clusters appear far heavier than our current baseline predicts with a cluster scale boost of 1.0. Whether the missing pull comes from unaccounted cold baryons, neutrino mass, or a genuine scale dependent shift in the echo macro boundary can only be tested once the loop secures catalogues containing direct X ray gas density and temperature profiles alongside lensing masses.

Second, our relativistic action still needs a complete cosmological calculation. We are developing a dust like kinetic term $K(Q)$ inside the scalar vector Lagrangian so the theory can mimic cold dark matter during the early universe and reproduce the acoustic peaks of the Cosmic Microwave Background without breaking galaxy or Solar System tests.

Third, many astronomical surveys publish either rotation speeds or starlight photometry, rarely both together in one clean table. The automated search queue is now targeting datasets that pair resolved hydrogen gas profiles with optical or infrared starlight, including LITTLE THINGS HI kinematics, GHASP mass models, low surface brightness dwarf galaxies, and planetary nebulae kinematics in outer early type galaxies. Each new dataset will be tested strictly without tuning parameters per galaxy, and only an improvement that clears all Python safety checks will ever update version 1.0.
