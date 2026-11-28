# The Screened 3D Cored Sphere Echo Theory
*(Living Research Proposal and Evidence Summary, updated 28 November 2026, 11:18 UTC)*

## 1. Plain English Overview

For nearly a century, astronomers have puzzled over how spiral galaxies hold themselves together. Stars and hydrogen gas near the outer rims of galaxies orbit far faster than ordinary Newtonian gravity from visible matter can allow. To prevent those outer stars from flying off into intergalactic space, the standard cosmological picture wraps every galaxy in a vast, invisible halo of dark matter.

On galaxy scales, however, dark matter halos feel clumsy. Decades of underground detectors and particle colliders have found no dark matter particle, yet every inferred halo obeys a tight mathematical pattern dictated entirely by the visible stars and gas. If dark matter were an independent cloud of particles shaped by chaotic galaxy mergers, it would have no obvious reason to stay locked so closely to ordinary atomic matter across galaxy after galaxy.

This research programme tests an alternative explanation. Rather than adding invisible particles, we examine whether gravity itself gains an extra pull when accelerations become extraordinarily weak. We model that extra pull as a gravitational echo sourced by visible stars and gas spread across a three dimensional cored sphere, paired with a screening switch that turns the extra gravity completely off in dense regions such as our Solar System. One fixed set of universal constants is locked down across every object we test, refusing to tune parameters galaxy by galaxy.

## 2. How the Gravity Law and Relativistic Action Work

Our model brings together five physical pieces to describe orbits, bent starlight, and the early universe.

First comes ordinary atomic mass. We calculate the standard Newtonian pull from the stars and hydrogen gas that telescopes directly observe. To convert starlight into stellar mass without adjusting each galaxy individually, the model uses two fixed mass to light ratios, $y_{\text{disk}} = 0.435$ for younger star forming spiral discs and $y_{\text{ETG}} = 0.854$ for older elliptical and spheroidal galaxies.

Second is the three dimensional cored sphere geometry. Whenever the ordinary Newtonian acceleration $g_{\text{bar}}$ drops near or below a universal threshold $g_\dagger = 1.28825 \times 10^{-10}\text{ m/s}^2$, an extra gravitational boost builds up across a cored sphere of core radius $R_c$. Two universal shape parameters, $\kappa = 0.5492$ and $\beta = -0.0366$, control this echo term, which extends out to a macro boundary at $R_{\text{macro}} = 200.0\text{ kpc}$ with a cluster scale multiplier currently held at $1.0$.

Third is Solar System screening. Near stars, planets, and spacecraft, ordinary gravity is millions of times stronger than $g_\dagger$. An exponential screening factor $\exp(-g_{\text{bar}} / g_{\text{screen}})$, governed by the threshold $g_{\text{screen}} = 9.625 \times 10^{-10}\text{ m/s}^2$, smoothly suppresses the echo term to zero in high acceleration regions. That keeps planetary orbits around the Sun indistinguishable from standard General Relativity.

In weak gravitational fields, the predicted circular speed $V_{\text{tot}}(R)$ at radius $R$ follows from the ordinary baryonic speed $V_{\text{bar}}(R)$ plus the screened echo contribution:

$$V_{\text{tot}}^2(R) = V_{\text{bar}}^2(R) + V_{\text{echo}}^2(R, g_\dagger, \kappa, \beta, R_c, R_{\text{macro}}) \exp\!\left(-\frac{g_{\text{bar}}(R)}{g_{\text{screen}}}\right)$$

Fourth is two dimensional Abel gravitational lensing projection. A rotation curve formula on its own cannot predict how light bends around massive foreground galaxies. Because telescopes observe a galaxy projected flat against the sky, our engine integrates the three dimensional cored sphere density along the line of sight into a two dimensional cylinder using an exact Abel projection. At the same time, the underlying theory ensures that bent light and orbiting stars respond to the same gravitational potential, keeping the post Newtonian parameter $\gamma = 1$.

Fifth is a relativistic scalar vector framework with a dust like mode for the early universe. To describe ripples in spacetime and the Cosmic Microwave Background without dark matter particles, we embed the screened law inside an action inspired by Aether Scalar Tensor gravity:

$$S = \int d^4x \sqrt{-g} \left[ \frac{R}{16\pi G} + \frac{1}{16\pi G} F(Q, Y) \exp\!\left(-\frac{|\nabla \Phi|}{g_{\text{screen}}}\right) + \lambda(A_\mu A^\mu + 1) + \mathcal{L}_{\text{matter}} \right]$$

In everyday terms, adding the unit timelike vector field $A_\mu$ guarantees that gravitational waves travel strictly at the speed of light, matching the binary neutron star merger GW170817, while preserving $\gamma = 1$ for lensing. Within this sector, a dust like mode $K(Q)$ governed by $\kappa_{\text{cmb,dust}} = 5.364$ reproduces the gravitational clustering of matter during the acoustic oscillations of the early universe.

## 3. Five Pillar Evidence and Numerical Proof So Far

Every proposed change to our equation must clear an automated Python safety gate across five distinct physical pillars before it can be accepted. The current engine, version 6.0, evaluates rotation curves, strong gravitational lensing, Solar System planetary tracking, gravitational wave speeds, and early universe acoustic peaks simultaneously without per object tuning.

| Benchmark or Regime | Sample Size | Key Result | Current Status |
| :--- | :--- | :--- | :--- |
| SPARC spiral galaxies | 175 galaxies | 22.29 km/s RMSE in five fold cross validation | Accepted baseline |
| Early type galaxies | LOOCV calibration | 50.48 km/s RMSE with mass to light ratio 0.854 | Accepted baseline |
| LITTLE THINGS dwarfs | 15 inclined galaxies | 14.96 km/s RMSE | Passing live gate |
| AWES HI survey | 289 of 568 galaxies | 95.16% pass rate, 5.54 km/s overshoot RMSE | Passing live gate |
| SLACS strong lensing | 70 lenses (Abel) and 85 SLACS X | 0.20 dex RMSE via 2D Abel projection, 25% to 40% excess near $g_{\text{screen}}$ | Passing live gate |
| Solar System Saturn bound | Cassini and DE440 | Quadrupole bound safe by a factor of 67,137.7 | Passing live gate |
| CMB acoustic peak ODE test | 75 mode conformal Newtonian solver | Peak ratios $R_{12} = 1.701$ and $R_{32} = 1.496$ (above 1.05 gate) | Passing live ODE gate |
| Galaxy clusters | SDSS, Abell, XXL, eFEDS, LC2, WINGS | SDSS M/L near 235 against mild baseline boost of 1.0 | Open tension |

On galactic scales, the SPARC sample fixes the core spiral behaviour across five fold cross validation, while leave one out cross validation on early type galaxies supports the higher stellar mass to light ratio of $0.854$ for older stellar populations. Earlier in the programme, we tested whether adjusting stellar mass to light ratios linearly with gas metallicity improved THINGS galaxy predictions, but out of sample errors worsened by 4.96 km/s and that idea was rejected. On independent dynamical tests, the frozen equation predicts the flat outer speeds of 15 inclined LITTLE THINGS dwarf galaxies to 14.96 km/s and passes 95.16% of 289 galaxies from the 568 galaxy AWES HI survey, with an overshoot error of 5.54 km/s.

In strong gravitational lensing, the 2D cylindrical Abel projection yields a 0.20 dex root mean square error across 70 SLACS lenses with $\gamma = 1$. That matches our earlier SLACS X check across 85 lenses, where the median Einstein radius of 4.07 kpc sits right near $g_{\text{screen}}$, cutting the echo term to roughly 36 per cent of its unscreened strength and producing a 25 to 40 per cent apparent mass excess consistent with normal stellar population bounds. Meanwhile, exponential screening keeps the anomalous quadrupole moment at Saturn 67,137.7 times below the tightest Cassini and DE440 tracking bounds ($|Q_2| \ll 1.6 \times 10^{-27}\text{ s}^{-2}$), and gravitational waves propagate strictly at the speed of light.

In the early universe, our conformal Newtonian ordinary differential equation integrator with the dust like mode ($\kappa_{\text{cmb,dust}} = 5.364$) yields a first to second peak ratio of $R_{12} = 1.701$ and a third to second peak ratio of $R_{32} = 1.496$, comfortably clearing the 1.05 third peak threshold in our 75 mode test. We remain cautious here because a simplified ODE check is not a full radiative transfer calculation, and the small scale damping tail still requires peer reviewed verification. Where the theory clearly falls short today is in massive galaxy clusters, where stacked SDSS weak lensing points to median mass to light ratios near 235, far beyond what the current baseline produces with a cluster scale boost of 1.0.

## 4. Latest Autonomous Discoveries and Self Improving Updates

The latest phase of the programme brought a major upgrade to our software infrastructure alongside continued testing against public astronomical catalogues.

On the engineering side, our research engine advanced to version 6.0, embedding both the exact 2D cylindrical Abel projection for strong lensing and the conformal Newtonian CMB ODE solver directly into the automated Python safety gate. Our version 5.0 autonomous code supervisor also demonstrated its built in safeguards on 28 November 2026 at 11:03 UTC, when an automated code edit failed verification and the Auto Revert Guard immediately restored the last verified solver backup, keeping all five live benchmarks green.

Across 33 analysed cycles in the cumulative tally, with the automated discovery loop now inspecting catalogues up through Cycle 38, the frozen equation parameters and relativistic action held completely unchanged because none of the recent datasets contained the resolved radial measurements needed to test a genuine modification:

1. Cycle 33 inspected the Matthews and collaborators low surface brightness HI catalogue (32 rows), which records global gas line widths and masses for giant galaxies such as Malin 1, but lacks inclinations and spatially resolved rotation curves required for an out of sample test.
2. Cycle 34 retrieved a table labelled as BELLS strong lensing (190 rows) that turned out to be the Nearby Field Galaxy Survey baryonic scaling catalogue, containing zero Einstein radii or lens distances.
3. Cycle 35 analysed six arXiv papers on CMB perturbations, recombination bispectra, and damping tail physics, confirming general lensing consistency and cluster baryon fraction limits without offering numerical Aether Scalar Tensor perturbation fits.
4. Cycles 36, 37, and 38 examined Chandra X-ray point sources in the single galaxy M104 (122 rows), low redshift quasar Lyman alpha absorber spectroscopy (357 rows), and Subaru weak lensing shear peak candidates (114 rows). Because none of those tables include radial intracluster gas masses or stellar mass profiles, they provided no empirical leverage on the echo law or the cluster scale boost.

In each cycle, the five pillar Python safety gate stayed green and the baseline constants remained locked.

## 5. Remaining Steps Toward Textbook Readiness

Two major scientific gaps still separate this framework from a peer reviewed textbook result.

First, we need resolved X-ray cluster gas profiles to test whether a megaparsec scale cluster boost can resolve the galaxy cluster discrepancy. Most cluster catalogues ingested so far provide total lensing masses, velocity dispersions, or shear peaks without separating visible stars from hot X-ray emitting gas. Until the discovery loop acquires radial gas mass and stellar mass profiles across rich clusters, the cluster scale multiplier must remain held at $1.0$ and the large shortfall against SDSS cluster lensing remains unresolved.

Second, we need full Boltzmann damping tail verification for the Cosmic Microwave Background. While our 75 mode conformal Newtonian ODE solver shows a healthy third acoustic peak ($R_{32} = 1.496$), an ODE integrator cannot replace a complete Boltzmann hierarchy calculation that tracks photon diffusion, polarisation, and high multipole damping at $\ell \sim 2000$ alongside current Hubble tension measurements.

Next, the automated search queue is targeting resolved HI and H alpha rotation curve surveys with full baryonic mass decompositions, including GHASP and LITTLE THINGS kinematic mass models, early type galaxy planetary nebulae kinematics, and cluster surveys that pair lensing with measured X-ray gas profiles.
