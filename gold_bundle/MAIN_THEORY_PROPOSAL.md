# The Screened 3D Cored Sphere Echo Theory
*(Living Research Proposal and Evidence Summary, updated 28 November 2026, 03:50 UTC)*

## 1. Plain English Overview

For nearly a century, astronomers have noticed a puzzle in how galaxies spin. Stars and gas near the outer edges of spiral galaxies travel much faster than ordinary Newtonian gravity from visible matter can sustain. To keep those outer stars from flying off into space, the standard model surrounds every galaxy with a vast, invisible halo of dark matter.

On galaxy scales, however, dark matter halos feel clumsy. Decades of underground detectors and particle colliders have not found a dark matter particle, and the invisible halos always appear to follow a strict mathematical rule dictated by the visible stars and gas alone. If dark matter is an independent cloud of particles with its own violent merger history, it has no obvious reason to stay locked so tightly to the ordinary atomic mass in every galaxy.

This research programme tests an alternative idea. Instead of inventing invisible particles, we examine whether gravity itself gains an extra pull when accelerations become extremely weak. We model that extra pull as a gravitational echo sourced by ordinary stars and gas spread across a three dimensional cored sphere, paired with a screening switch that turns the extra gravity completely off in dense environments like our Solar System. Just as importantly, the model locks down a single set of universal constants across every object we test, refusing to tune parameters galaxy by galaxy.

## 2. How the Gravity Law Works

Our model combines three straightforward physical pieces to predict how fast stars and gas should orbit at any radius inside a galaxy.

First comes ordinary atomic mass. We calculate the Newtonian pull from the stars and hydrogen gas that telescopes directly observe. To convert infrared and optical starlight into stellar mass without adjusting each galaxy individually, the model uses two fixed mass to light ratios, $y_{\text{disk}} = 0.435$ for young spiral disks and $y_{\text{ETG}} = 0.854$ for older elliptical and lenticular galaxies.

Second is the three dimensional cored sphere echo. Whenever the ordinary gravitational acceleration $g_{\text{bar}}$ drops near or below a universal threshold $g_\dagger = 1.28825 \times 10^{-10}\text{ m/s}^2$, an extra gravitational boost builds up across a cored sphere geometry of core radius $R_c$. This echo term is governed by two universal shape parameters, $\kappa = 0.5492$ and $\beta = -0.0366$, and reaches an outer macro boundary at $R_{\text{macro}} = 200.0\text{ kpc}$ with a cluster scale multiplier currently held at $1.0$.

Third is Solar System screening. Near stars, planets, and spacecraft, ordinary gravity is millions of times stronger than $g_\dagger$. An exponential screening factor $\exp(-g_{\text{bar}} / g_{\text{screen}})$, set by the screening threshold $g_{\text{screen}} = 9.625 \times 10^{-10}\text{ m/s}^2$, suppresses the echo term smoothly to zero in high acceleration regions. That keeps planetary orbits around the Sun indistinguishable from standard General Relativity.

Written structurally, the predicted circular speed $V_{\text{tot}}(R)$ at radius $R$ follows from the ordinary baryonic speed $V_{\text{bar}}(R)$ plus the screened echo contribution:

$$V_{\text{tot}}^2(R) = V_{\text{bar}}^2(R) + V_{\text{echo}}^2(R, g_\dagger, \kappa, \beta, R_c, R_{\text{macro}}) \exp\!\left(-\frac{g_{\text{bar}}(R)}{g_{\text{screen}}}\right)$$

A galaxy rotation formula on its own cannot describe how light bends around massive galaxies or how ripples in spacetime travel across the universe. Alongside the galaxy law, we are developing a relativistic scalar vector action inspired by Aether Scalar Tensor gravity:

$$S = \int d^4x \sqrt{-g} \left[ \frac{R}{16\pi G} + \frac{1}{16\pi G} F(Q, Y) \exp\!\left(-\frac{|\nabla \Phi|}{g_{\text{screen}}}\right) + \lambda(A_\mu A^\mu + 1) + \mathcal{L}_{\text{matter}} \right]$$

In plain terms, adding the unit timelike vector field $A_\mu$ guarantees that bent starlight and orbiting stars respond to the exact same gravitational potential, preserving the post Newtonian lensing parameter $\gamma = 1$. At the same time, gravitational waves travel strictly at the speed of light, matching the binary neutron star observation GW170817.

## 3. Evidence and Proof So Far

Every proposed change to the equation must pass an automated Python safety gate before it can be accepted. The current frozen baseline, version 1.0, holds across our calibration sets and independent dynamical benchmarks, though galaxy clusters remain an unsolved challenge.

| Benchmark or Regime | Sample Size | Key Result | Current Status |
| :--- | :--- | :--- | :--- |
| SPARC spiral galaxies | 175 galaxies | 22.29 km/s RMSE in five fold cross validation | Accepted baseline |
| Early type galaxies | LOOCV calibration | 50.48 km/s RMSE with $y_{\text{ETG}} = 0.854$ | Accepted baseline |
| LITTLE THINGS dwarfs | 15 inclined galaxies | 14.96 km/s RMSE | Passing live gate |
| AWES HI survey | 289 galaxies | 95.16% pass rate, 5.54 km/s overshoot RMSE | Passing live gate |
| Solar System Saturn bound | Cassini and DE440 | Quadrupole bound safe by a factor of 67,138 | Passing live gate |
| Waves and strong lensing | GW170817 and SLACS VIII | $c_T = c$ within $10^{-15}$, dispersion ratio 0.989 | Consistent with $\gamma = 1$ |
| SDSS cluster weak lensing | 560 stacked radial bins | Median M/L of 235 vs mild 2 to 3x model boost | Open tension, needs gas mass |

The SPARC sample establishes the core behaviour of spiral disks across five fold cross validation, while leave one out cross validation on early type galaxies supports a higher mass to light ratio of $0.854$ for older stellar populations. On independent checks, the frozen equation predicts the flat outer speeds of 15 well inclined LITTLE THINGS dwarf galaxies to within 14.96 km/s and clears 95.16% of 289 galaxies from the AWES HI survey. Earlier in the programme, we also tested whether adjusting mass to light ratios linearly with gas metallicity improved THINGS galaxy predictions, but out of sample errors worsened by 4.96 km/s and the idea was rejected.

In the Solar System, exponential screening keeps the anomalous quadrupole moment at Saturn more than 67,000 times below the tightest Cassini and DE440 tracking limits. On cosmological scales, the relativistic action respects the GW170817 gravitational wave speed limit, and strong lensing statistics from SLACS VIII show that lensing velocity dispersions ($262.7\text{ km/s}$ on average) closely match stellar velocity dispersions ($265.6\text{ km/s}$), giving a ratio of $0.989$ right where $\gamma = 1$ predicts. Where the model struggles is in massive galaxy clusters, where stacked SDSS weak lensing points to much higher mass to light ratios than our current baseline produces.

## 4. What Changed and Latest Progress

Across 14 analysed discovery cycles, and through the most recent automated runs ending with Cycle 19 on 28 November 2026, version 1.0 of the equation has remained completely unchanged. Every live benchmark gate stayed green, and no proposed amendment earned an upgrade. Rather than forcing speculative changes onto incomplete catalogues, the automated pipeline correctly chose to hold the baseline across six consecutive cycles.

Cycles 14 and 17 examined strong gravitational lensing catalogues from the Sloan Lens ACS survey, covering 63 modelled lenses in SLACS V and 84 lens environments in SLACS VIII. These massive early type galaxies probe the high acceleration regime where Solar System style screening begins to turn off the echo term. While SLACS VIII offered valuable confirmation that light bending and star motions feel the same potential, SLACS V lacks near infrared stellar masses and SLACS VIII lacks Einstein radii and source redshifts, leaving too many missing pieces to calibrate screening parameters cleanly.

Cycles 15 and 16 pulled in dwarf galaxy records, namely raw radio cube headers for UGCA 105 and hydrogen alpha kinematics for 68 dwarf galaxies in the SHalphaDE survey. In the SHalphaDE dwarfs, measured rotation speeds and velocity dispersions sit comfortably inside the low acceleration behaviour predicted by our baseline without per galaxy tuning. Because both VizieR tables held summary or header metadata rather than full radial mass profiles of stars and gas, neither warranted modifying universal parameters.

Cycle 18 analysed 26 low surface brightness galaxies from de Blok and collaborators across 2,825 catalogue rows. These diffuse systems live far below $g_\dagger$, where screening turns off and the echo term carries almost all the orbital speed. Galaxies with complete profiles, such as NGC 1560, UGC 4325, and NGC 4395, align well with our fixed spiral mass to light ratio of $0.435$. However, 117 of the 484 radial points lack gas speeds, 177 lack stellar disk profiles, and older optical photometry introduces sizeable measurement scatter, so holding the baseline was the honest choice.

Cycle 19 provided the sharpest reality check yet by examining weak gravitational lensing across 560 stacked radial and richness bins of SDSS galaxy clusters. Near the central bright galaxy, the measured mass to light ratio is modest at 10 to 90 solar units, but across the wider cluster body between 1 and 10 Mpc/h it rises to a median of 235 solar units and reaches nearly 395 at the 90th percentile. With the cluster scale multiplier frozen at $1.0$, our echo law delivers only a mild two to three times boost over visible baryons on those scales. That hints that galaxy clusters may genuinely require a macro boost, yet without hot gas mass profiles in the catalogue to account for unseen intracluster gas, the pipeline refused to guess a number.

## 5. Open Questions and Next Steps

Although the theory performs reliably across spiral and dwarf galaxies while respecting Solar System and gravitational wave limits, several major tests remain open.

Galaxy clusters are our clearest empirical hurdle. Whether the macro scale radius $R_{\text{macro}}$ or an explicit cluster boost can explain weak lensing mass to light ratios without spoiling galaxy rotation curves cannot be settled until we ingest cluster catalogues that pair lensing masses with direct hot gas mass measurements.

Strong lensing inside massive elliptical galaxies also needs a quantitative test. Combining SLACS Einstein radii with modern near infrared photometry will let us measure $g_{\text{bar}}$ directly at the Einstein radius and test the exact shape of the screening transition between $g_\dagger$ and $g_{\text{screen}}$.

On the largest scales of all, our relativistic action still has to reproduce the acoustic peaks of the Cosmic Microwave Background. Developing a dust like kinetic function $K(Q)$ for the scalar and vector fields so that early universe fluctuations behave like cold dark matter prior to galaxy formation remains our main theoretical milestone.

In the near term, the automated discovery queue is shifting away from summary catalogues toward datasets with complete radial decompositions of stars, gas, and kinematics, including GHASP Fabry Perot rotation curves, LITTLE THINGS radial mass models, and planetary nebulae kinematics in early type galaxies. Only full radial profiles let the Python safety gate put new hypotheses through genuine out of sample tests.
