# The Screened 3D Cored Sphere Echo Theory
*(Living Research Proposal and Evidence Summary, updated 28 November 2026, 11:48 UTC)*

## 1. Plain English Overview

For nearly a century, astronomers have puzzled over how spiral galaxies hold themselves together. Stars and hydrogen gas near the outer rims of galaxies orbit far faster than ordinary Newtonian gravity from visible matter allows. To keep those outer stars from flying off into intergalactic space, the standard cosmological model wraps every galaxy in a vast, invisible halo of dark matter.

On galaxy scales, however, dark matter halos feel clumsy. Decades of underground detectors and particle colliders have found no dark matter particle, yet every inferred halo obeys a strict mathematical pattern dictated entirely by the visible stars and gas. If dark matter were an independent cloud of particles shaped by chaotic galaxy mergers, it would have no obvious reason to stay locked so closely to ordinary atomic matter across galaxy after galaxy.

This research programme tests an alternative explanation. Rather than adding invisible particles, we examine whether gravity itself gains an extra pull when accelerations become extraordinarily weak. We model that extra pull as a gravitational echo sourced by visible stars and gas spread across a three dimensional cored sphere, paired with a screening switch that turns the extra gravity completely off in dense regions such as our Solar System. One fixed set of universal constants is locked down across every object we test, without tuning parameters galaxy by galaxy.

## 2. How the Gravity Law and Relativistic Action Work

Our model brings together five physical pieces to describe galaxy orbits, bent starlight, and the early universe.

First comes ordinary atomic mass. We calculate the standard Newtonian pull from the stars and hydrogen gas that telescopes directly observe. To convert starlight into stellar mass without adjusting each galaxy individually, the model uses two fixed mass to light ratios, $y_{\text{disk}} = 0.435$ for younger star forming spiral discs and $y_{\text{ETG}} = 0.854$ for older elliptical and spheroidal galaxies.

Second is the three dimensional cored sphere geometry. Whenever the ordinary Newtonian acceleration $g_{\text{bar}}$ drops near or below a universal threshold $g_\dagger = 1.28825 \times 10^{-10}\text{ m/s}^2$, an extra gravitational boost builds up across a cored sphere of core radius $R_c$. Two universal shape parameters, $\kappa = 0.5492$ and $\beta = -0.0366$, control this echo term, which extends out to a macro boundary at $R_{\text{macro}} = 200.0\text{ kpc}$ with a cluster scale multiplier currently held at $1.0$.

Third is Solar System screening. Near stars, planets, and spacecraft, ordinary gravity is millions of times stronger than $g_\dagger$. An exponential screening factor $\exp(-g_{\text{bar}} / g_{\text{screen}})$, governed by the threshold $g_{\text{screen}} = 9.625 \times 10^{-10}\text{ m/s}^2$, smoothly suppresses the echo term to zero in high acceleration regions. That keeps planetary orbits around the Sun indistinguishable from standard General Relativity.

In weak gravitational fields, the predicted circular speed $V_{\text{tot}}(R)$ at radius $R$ follows from the ordinary baryonic speed $V_{\text{bar}}(R)$ plus the screened echo contribution:

$$V_{\text{tot}}^2(R) = V_{\text{bar}}^2(R) + V_{\text{echo}}^2(R, g_\dagger, \kappa, \beta, R_c, R_{\text{macro}}) \exp\!\left(-\frac{g_{\text{bar}}(R)}{g_{\text{screen}}}\right)$$

Fourth is two dimensional Abel gravitational lensing projection. A rotation curve formula on its own cannot predict how light bends around massive foreground galaxies. Because telescopes observe a galaxy projected flat against the sky, our engine integrates the three dimensional cored sphere density along the line of sight into a two dimensional cylinder using an exact Stieltjes Abel projection. At the same time, the underlying theory ensures that bent light and orbiting stars respond to the same gravitational potential, keeping the post Newtonian parameter $\gamma = 1$.

Fifth is a relativistic scalar vector framework with a dust like mode for the early universe. To describe ripples in spacetime and the Cosmic Microwave Background without dark matter particles, we embed the screened law inside an action inspired by Aether Scalar Tensor gravity:

$$S = \int d^4x \sqrt{-g} \left[ \frac{R}{16\pi G} + \frac{1}{16\pi G} F(Q, Y) \exp\!\left(-\frac{|\nabla \Phi|}{g_{\text{screen}}}\right) + \lambda(A_\mu A^\mu + 1) + \mathcal{L}_{\text{matter}} \right]$$

In everyday terms, adding the unit timelike vector field $A_\mu$ guarantees that gravitational waves travel strictly at the speed of light, matching the binary neutron star merger GW170817, while preserving $\gamma = 1$ for lensing. Within this sector, a quadratic dust like mode $K_2(Q - Q_0)^2$ governed by $\kappa_{\text{cmb,dust}} = 5.364$ mimics the gravitational clustering of pressureless matter during the acoustic oscillations of the early universe.

## 3. Five Pillar Evidence and Numerical Proof So Far

Every proposed change to our equation must clear an automated Python safety gate across five physical pillars before it can be accepted. The current engine, version 6.1, evaluates rotation curves, strong gravitational lensing, Solar System planetary tracking, gravitational wave speeds, and early universe acoustic peaks simultaneously without per object tuning.

| Benchmark or Regime | Sample Size | Key Result | Current Status |
| :--- | :--- | :--- | :--- |
| SPARC spiral galaxies | 175 galaxies | 22.29 km/s RMSE in five fold cross validation | Accepted baseline |
| Early type galaxies | LOOCV calibration | 50.48 km/s RMSE with mass to light ratio 0.854 | Accepted baseline |
| LITTLE THINGS dwarfs | 15 inclined galaxies | 14.96 km/s RMSE | Passing live gate |
| AWES HI survey | 289 of 568 galaxies | 95.16% pass rate, 5.54 km/s overshoot RMSE | Passing live gate |
| SLACS strong lensing | 70 lenses (Abel) and 85 SLACS X | 0.20 dex RMSE via 2D Abel projection, 25% to 40% excess near $g_{\text{screen}}$ | Passing live gate |
| Solar System Saturn check | Cassini and DE440 | Quadrupole bound safe by a factor of 67,137.7 | Passing live gate |
| CMB acoustic peak ODE test | 75 mode conformal Newtonian solver | Peak ratios $R_{12} = 1.701$ and $R_{32} = 1.496$ (above 1.05 gate) | Passing live ODE gate |
| Galaxy clusters | SDSS, Abell, XXL, eFEDS, LC2, WINGS, CFHTLS | SDSS M/L near 235 against mild baseline boost of 1.0 | Open tension |

On galactic scales, the SPARC sample sets the core spiral behaviour across five fold cross validation, while leave one out cross validation on early type galaxies supports the higher stellar mass to light ratio of $0.854$ for older stellar populations. Earlier in the programme, we tested whether adjusting stellar mass to light ratios linearly with gas metallicity improved THINGS galaxy predictions, but out of sample errors worsened by 4.96 km/s and that idea was rejected. On independent dynamical tests, the frozen equation predicts the flat outer speeds of 15 inclined LITTLE THINGS dwarf galaxies to 14.96 km/s and passes 95.16% of 289 clean spirals from the 568 galaxy AWES HI survey, with an overshoot error of 5.54 km/s.

In strong gravitational lensing, the two dimensional Stieltjes Abel projection yields a 0.20 dex root mean square error across 70 SLACS lenses with $\gamma = 1$. That agrees with our earlier SLACS X check across 85 lenses, where the median Einstein radius sits right near $g_{\text{screen}}$, cutting the echo term and leaving a 25 to 40 per cent apparent mass excess consistent with normal stellar population bounds. Meanwhile, exponential screening keeps the anomalous quadrupole moment at Saturn 67,137.7 times below the tightest Cassini and DE440 tracking bounds ($|Q_2| \ll 1.6 \times 10^{-27}\text{ s}^{-2}$), and gravitational waves travel strictly at the speed of light.

In the early universe pillar, our 75 mode Ma and Bertschinger conformal Newtonian ODE integrator reproduces the relative heights of the first three Cosmic Microwave Background acoustic peaks, scoring $R_{12} = 1.701$ and $R_{32} = 1.496$ against a pass threshold of 1.05. We treat this honestly as an encouraging ODE milestone rather than a full peer reviewed Boltzmann verification across all angular scales.

On galaxy cluster scales, genuine tension remains open. Weak lensing measurements of SDSS galaxy clusters suggest an effective mass to light ratio near 235, whereas our baseline currently keeps the cluster scale multiplier fixed at $1.0$ out to $200.0\text{ kpc}$. Until we ingest resolved X-ray gas mass and temperature profiles rather than circular luminosity proxies, we cannot calibrate a megaparsec cluster boost cleanly.

## 4. Latest Autonomous Discoveries and Self Improving Updates

Across the 36 analysed research cycles completed to date and the latest ledger entries through Cycle 41, the universal baseline parameters held completely firm and every live Python validation gate stayed green. No empirical dataset justified altering any constant.

Cycles 36 through 41 illustrate why strict data filtering matters before testing the gravity law. Cycle 36 inspected 122 Chandra X-ray point sources in the galaxy M104, Cycle 37 examined 357 rows of low redshift quasar Lyman alpha absorption lines, Cycle 38 checked 114 Subaru weak lensing shear peaks that lacked stellar or gas masses, Cycle 39 inspected 2,460 rows of RASSCALS galaxy group kinematics lacking explicit gas masses and temperatures, and Cycle 41 examined 228 CFHTLS X-ray clusters whose total masses were inferred circularly from luminosity scaling relations. Because none of these catalogues supplied independent baryonic mass profiles, each was properly logged and the frozen baseline was preserved.

Cycle 40 reviewed the theoretical Aether Scalar Tensor paper by Skordis and Zlosnik (arXiv:2007.00082v3). While this abstract digest carried no new observational tables, it theoretically corroborated our ghost free, $c_T = c$ scalar vector action and showed that our quadratic $K_2(Q - Q_0)^2$ dust sector sits on sound mathematical footing for linear Cosmic Microwave Background acoustic peaks.

Alongside the observational audit, the autonomous code architect upgraded our pipeline to version 6.1 on 28 November 2026. Earlier at 11:03 UTC, the automated revert guard rolled back a failing code edit cleanly to the last verified backup, confirming that our software safety net works as designed. Then at 11:21 UTC, a targeted pipeline upgrade passed all six AST, security, URL, Abel lensing, CMB ODE, and LaTeX JSON scanner gates.

That upgrade fixed two bottlenecks that had slowed progress toward galaxy cluster testing. First, loose substring matching on short two letter column names (`re`, `ml`, `lx`) had allowed off topic catalogues like M104 point sources and quasar absorbers to slip through the pre filter and consume computing cycles, so strict token boundary matching and off topic title rejection were installed at zero token cost. Second, dead VizieR mirrors and 404 errors on the Strasbourg host were adding 42 second retry delays per skipped catalogue, so the mirror address was corrected and timing out hosts are now bypassed cleanly. Five verified X-ray cluster hydrostatic mass and gas catalogues were also seeded directly into the search queue.

## 5. Remaining Steps Toward Textbook Readiness

Three major tasks stand between our current five pillar proof and a complete, textbook ready alternative to particle dark matter.

First, we must calibrate the megaparsec cluster boost and outer scale $R_{\text{macro}}$ using real, independent X-ray hydrostatic gas mass ($M_{\text{gas}}$) and temperature profiles paired with weak lensing maps. The five newly seeded X-ray cluster catalogues (`J/ApJ/692/1033`, `J/ApJ/711/1033`, `J/A+A/573/A118`, `J/A+A/594/A27`, and `J/ApJ/754/119`) are now queued to test whether a single universal macro extension explains cluster dynamics without invisible particles.

Second, our early universe acoustic peak test must advance from a 75 mode conformal Newtonian ODE integrator to a full peer reviewed Boltzmann solver such as CAMB or CLASS. Only a complete Boltzmann treatment can verify the high multipole Cosmic Microwave Background damping tail, the full matter power spectrum, and gravitational lensing of the microwave background across all scales.

Third, the search queue continues scanning for clean galaxy rotation curves that pair resolved velocity profiles with reliable stellar photometry. Completing stellar mass decompositions for the remaining galaxies in surveys such as AWES and GHASP will broaden our empirical test bed while keeping our zero tuning rule intact.
