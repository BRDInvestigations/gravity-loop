# The Screened 3D Cored Sphere Echo Theory
*(Living Research Proposal and Evidence Summary, updated 28 November 2026, 04:46 UTC)*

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
| Waves and strong lensing | GW170817 and SLACS | Wave speed matches light within $10^{-15}$, $\gamma = 1$ | Consistent so far |
| Galaxy clusters | SDSS, eFEDS, LC2, WINGS | SDSS M/L of 235 vs mild baseline boost; new tables lack gas mass | Open tension |

The SPARC sample establishes the core behaviour of spiral discs across five fold cross validation, while leave one out cross validation on early type galaxies supports the higher mass to light ratio of $0.854$ for older stellar populations. On independent tests, the frozen equation predicts the flat outer speeds of 15 well inclined LITTLE THINGS dwarf galaxies to within 14.96 km/s and passes 95.16% of 289 galaxies drawn from the 568 galaxy AWES HI survey, with an overshoot error of just 5.54 km/s. Earlier in the programme, we tested whether adjusting mass to light ratios linearly with gas metallicity improved THINGS galaxy predictions, but out of sample errors worsened by 4.96 km/s and that idea was rejected.

In the Solar System, exponential screening keeps the anomalous quadrupole moment at Saturn 67,138 times below the tightest Cassini and DE440 tracking limits. On larger scales, the relativistic action honours the GW170817 gravitational wave speed limit, and $\gamma = 1$ matches strong lensing behaviour in SLACS, although the SLACS catalogues ingested so far lacked near infrared stellar masses for an exact fit. Where the model clearly struggles is in massive galaxy clusters, where stacked SDSS weak lensing points to median mass to light ratios near 235, far higher than our current baseline produces.

## 4. What Changed and Latest Progress

Across 22 analysed cycles, with the automated discovery loop now reaching Cycle 27 on 28 November 2026, version 1.0 of the equation has remained completely unchanged. Every live Python benchmark gate stayed green, and no proposed amendment earned an upgrade. Rather than forcing speculative changes onto incomplete catalogues, the pipeline held the baseline firm across every recent test.

The latest rotation curve cycles examined galaxies in demanding environments and uncovered clear data limits. Cycle 18 inspected 26 low surface brightness galaxies from de Blok and collaborators, where accelerations sit well below $g_\dagger$. Galaxies with full star and gas decompositions, such as NGC 1560, UGC 4325, and NGC 4395, matched the universal spiral disc ratio of $0.435$, though missing gas and stellar profiles across other radii prevented a whole sample test. Cycle 20 checked slit spectra for 10 high surface brightness galaxies that lacked distances and inclinations.

Cycle 22 then analysed optical long slit spectroscopy for the giant low surface brightness galaxy UGC 1378. Its kinematics reveal an old, metal rich central bulge aged roughly 8 to 10 Gyr inside a younger, metal poor outer disc aged 2 to 5 Gyr, with a projected rotation half amplitude near 268 km/s and a central velocity dispersion around 143 km/s. While this stellar population gradient fits well with our split between $y_{\text{ETG}} = 0.854$ for old bulges and $y_{\text{disk}} = 0.435$ for outer discs, the catalogue omitted radial neutral hydrogen surface densities, preventing a parameter free rotation curve test. Cycle 24 reviewed 400 low surface brightness and superthin galaxies, which offered only integrated photometry and single global rotation speeds with no radial profiles, no hydrogen gas masses, and no linking key between the photometry and parameter tables. Cycle 25 checked 2,851 submillimetre continuum detections from SCUBA-2 DR1, which contain flux measurements only and no kinematic curves.

On the cluster and lensing side, Cycles 21, 23, 26, and 27 all ran into the same observational gap. Cycle 23 ingested 457 eFEDS clusters and groups, Cycle 26 ingested the CoMaLit LC2 compilation of 876 weak lensing mass reconstructions across 505 unique clusters, and Cycle 27 examined the WINGS and OmegaWINGS survey covering 76 clusters, 3,000 cluster members, and 1,572 field galaxies. Median WINGS clusters show velocity dispersions near 696 km/s inside $R_{200} = 1.496\text{ Mpc}$, implying circular speeds around 1,205 km/s that underline the scale of the cluster mass puzzle. However, hot intracluster gas makes up 85 to 90 per cent of all ordinary atomic mass in galaxy clusters, and none of these catalogues supplied direct X-ray gas mass, electron density, or temperature profiles. Estimating gas mass from X-ray luminosity using standard dark matter scaling relations would introduce circularity, so the pipeline recorded these catalogues as metadata checks and left the baseline untouched.

## 5. Open Questions and Next Steps

Three major challenges remain unresolved and sit at the front of our programme.

1. Full galaxy cluster dynamics: we have not yet explained why stacked cluster weak lensing and high cluster velocity dispersions require much larger effective gravitational boosts than our current `cluster_scale_boost` of $1.0$ and $R_{\text{macro}}$ of $200.0\text{ kpc}$ provide. Testing this cleanly requires cluster catalogues that include direct X-ray gas mass profiles alongside lensing or dynamical masses.
2. Quantitative gravitational lensing tests: while our relativistic action naturally gives $\gamma = 1$, we still need lensing catalogues paired with reliable near infrared stellar masses and measured gas reservoirs to run direct, object by object predictions.
3. Cosmic Microwave Background acoustic peaks: our relativistic action still needs a working cosmological sector. Developing the dust like scalar and vector mode $K(Q)$ is currently in progress to see whether the theory can reproduce the early universe acoustic spectrum without cold dark matter particles.

To move past recent metadata bottlenecks on galaxy scales, the automated search queue is now targeting catalogues that pair resolved kinematics with complete atomic gas and stellar profiles. Priority targets include GHASP $\text{H}\alpha$ Fabry-Perot rotation curves, detailed LITTLE THINGS hydrogen mass models, dwarf and low surface brightness rotation surveys, and planetary nebulae kinematics in early type galaxies.
