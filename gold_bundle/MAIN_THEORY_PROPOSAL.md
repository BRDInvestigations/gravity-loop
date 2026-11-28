# The Screened 3D Cored Sphere Echo Theory
*(Living Research Proposal and Evidence Summary, updated 28 November 2026, 15:59 UTC)*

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
| Galaxy clusters | SDSS, XXL, eFEDS, LC2, WINGS, Liu et al. 186 | Roughly 27% mass deficit at $R_{500}$ with baseline boost of 1.0 | Open tension |

On galactic scales, the SPARC sample sets the core spiral behaviour across five fold cross validation, while leave one out cross validation on early type galaxies supports the higher stellar mass to light ratio of $0.854$ for older stellar populations. Earlier in the programme, we tested whether adjusting stellar mass to light ratios linearly with gas metallicity improved THINGS galaxy predictions, but out of sample errors worsened by 4.96 km/s and that idea was rejected. On independent dynamical tests, the frozen equation predicts the flat outer speeds of 15 inclined LITTLE THINGS dwarf galaxies to 14.96 km/s and passes 95.16% of 289 clean spirals from the 568 galaxy AWES HI survey, with an overshoot error of 5.54 km/s.

In strong gravitational lensing, the two dimensional Stieltjes Abel projection yields a 0.20 dex root mean square error across 70 SLACS lenses with $\gamma = 1$. That agrees with our earlier SLACS X check across 85 lenses, where the median Einstein radius sits right near $g_{\text{screen}}$, cutting the echo term and leaving a 25 to 40 per cent apparent mass excess consistent with normal stellar population bounds. Meanwhile, exponential screening keeps the anomalous quadrupole moment at Saturn 67,137.7 times below the tightest Cassini and DE440 tracking bounds ($|Q_2| \ll 1.6 \times 10^{-27}\text{ s}^{-2}$), and gravitational waves travel strictly at the speed of light ($|c_T/c - 1| < 10^{-15}$).

In the early universe, our 75 mode conformal Newtonian solver integrates the linear perturbation equations and produces a first to second acoustic peak ratio of $R_{12} = 1.701$ and a third to second peak ratio of $R_{32} = 1.496$, clearing our 1.05 threshold with $\kappa_{\text{cmb,dust}} = 5.364$. We remain candid that this internal ODE solver is an encouraging linear check rather than a substitute for a full, peer reviewed cosmological Boltzmann code.

Galaxy clusters remain our clearest open tension. While the baseline equation with `cluster_scale_boost` set to $1.0$ reproduces galaxies accurately, massive galaxy clusters still appear slightly heavier in lensing and X-ray observations than the unboosted echo predicts.

## 4. Latest Autonomous Discoveries and Self Improving Updates

Before our most recent observational checks, the autonomous code architect upgraded the pipeline on 28 November 2026 at 11:21 UTC to remove two bottlenecks that were slowing cluster discovery. First, loose two letter substring matching in the column prefilter had allowed off topic tables, including X-ray point sources in M104, quasar Lyman alpha absorbers, and massless weak lensing peak lists, to waste analysis cycles. Replacing that check with strict token boundary matching and title filtering now rejects irrelevant catalogues at zero cost. Second, broken VizieR mirror endpoints and slow timeout retries were adding 42 second delays to skipped tables. Switching to the active Strasbourg mirror, penalising chronic timeout hosts, and adding five targeted X-ray cluster hydrostatic gas seeds cleared the path for direct cluster testing. All six automated syntax, security, URL, Abel lensing, CMB ODE, and LaTeX JSON scanner gates passed cleanly.

Across the latest batch of research cycles through Cycle 48, the automated loop strictly preserved our version 6.1 baseline parameters, returning either `HOLD_BASELINE` or `CATALOG_METADATA_ONLY` on every run while all five live Python benchmark gates stayed green.

On the observational front, Cycles 43 through 47 tested new cluster datasets against our frozen law. Cycle 43 analysed 317 cluster mass sparsity ratios ($M_{200c}/M_{500c} \approx 1.47$) and 106 gas mass fractions ($f_{\text{gas}} \approx 0.13$) from `J/ApJ/911/82`, pointing to only a modest outer cluster shortfall under `cluster_scale_boost = 1.0`, though the two tables covered disjoint clusters without matched radii or radial profiles. Cycle 45 reviewed 227 Chandra and Planck clusters (`J/ApJ/914/58`), which reported integrated thermal proxies rather than radially deprojected profiles. Cycle 46 examined 3D electron density profiles for 5 high redshift SPT clusters (`J/A+A/617/A64`), where 90% of temperature bins were empty and independent lensing or stellar masses were absent. Most informatively, Cycle 47 evaluated 186 X-ray clusters from Liu et al. (`J/A+A/637/A58`), finding a median total mass of $6.190 \times 10^{14} M_\odot$ and median gas mass of $0.845 \times 10^{14} M_\odot$. Including about 15% stellar mass from central and intracluster stars, our unboosted baseline predicts roughly $4.5 \times 10^{14} M_\odot$ at $R_{500}$, leaving an apparent 27% deficit. Because this catalogue lacks individual $R_{500}$ radii, stellar masses, and radial density curves, the loop rightly refused to tune `cluster_scale_boost` on incomplete proxies.

On the theoretical front, Cycles 44 and 48 reviewed recent Aether Scalar Tensor (AeST) literature from arXiv. Those studies confirm that the full AeST Hamiltonian carries six physical degrees of freedom with ghost free massive modes and luminal gravitational waves, aligning well with our relativistic action. At the same time, recent weak lensing analyses warn that standard AeST enters an oscillatory potential regime beyond a finite galactocentric radius, creating tension with extended galaxy to galaxy weak lensing measurements. Holding our macro boundary at $R_{\text{macro}} = 200.0\text{ kpc}$ and our cluster boost at $1.0$ avoids premature oscillatory roll off while we wait for resolved radial cluster and outer halo profiles.

## 5. Remaining Steps Toward Textbook Readiness

To move this programme from a strong galaxy scale fit to a complete cosmological framework, three specific steps remain open.

First, we need resolved X-ray and lensing galaxy cluster profiles to test `cluster_scale_boost` and `R_macro_kpc` cleanly out of sample. Suitable catalogues must pair radially deprojected gas density $n_e(r)$ and temperature $T(r)$ curves with brightest cluster galaxy stellar masses and independent hydrostatic or gravitational lensing masses, such as X-COP, CLASH, and the five hydrostatic X-ray cluster tables newly queued in our search pipeline.

Second, the early universe dust mode needs full peer reviewed Boltzmann verification. While our 75 mode conformal Newtonian ODE test passes the third acoustic peak gate, it does not yet evolve the complete Silk damping tail, CMB polarisation spectra, or late time Integrated Sachs Wolfe effects. Implementing our screened scalar vector action inside a standard public Boltzmann solver such as CLASS or CAMB remains the decisive next step for cosmology.

Third, guided by the latest AeST literature, we plan to test the outer 200 kpc echo profile directly against extended weak lensing shear profiles around isolated galaxies. Checking whether the screened 3D cored sphere avoids the large radius oscillations seen in standard AeST will tell us whether the macro scale transition holds cleanly from dwarf galaxies all the way up to megaparsec cluster environments.
