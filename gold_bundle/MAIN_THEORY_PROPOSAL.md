# The Screened 3D Cored Sphere Echo Theory
*(Living Research Proposal and Evidence Summary, updated 28 November 2026, 04:17 UTC)*

## 1. Plain English Overview

For nearly a century, astronomers have wrestled with a puzzle in how galaxies spin. Stars and hydrogen gas near the outer edges of spiral galaxies move far faster than ordinary Newtonian gravity from visible matter can sustain. To stop those outer stars from flying off into space, the standard cosmological picture surrounds every galaxy with a vast, invisible halo of dark matter.

On galaxy scales, however, dark matter halos feel clumsy. Decades of underground detectors and particle colliders have found no dark matter particle, yet every invisible halo appears to obey a strict mathematical rule dictated solely by the visible stars and gas. If dark matter were an independent cloud of particles shaped by chaotic mergers, it would have no obvious reason to stay locked so tightly to ordinary atomic matter in galaxy after galaxy.

This research programme tests an alternative explanation. Instead of adding invisible particles, we examine whether gravity itself gains an extra pull when accelerations become extraordinarily weak. We model that extra pull as a gravitational echo sourced by visible stars and gas spread across a three dimensional cored sphere, paired with a screening switch that turns the extra gravity completely off in dense environments such as our Solar System. Crucially, the theory locks down a single set of universal constants across every object we test, refusing to tune parameters galaxy by galaxy.

## 2. How the Gravity Law Works

Our model combines three physical pieces to predict how fast stars and gas should orbit at any distance from a galaxy centre.

First comes ordinary atomic mass. We calculate the Newtonian gravitational pull from the stars and hydrogen gas that telescopes directly observe. To convert starlight into stellar mass without adjusting each galaxy individually, the model uses two fixed mass to light ratios, $y_{\text{disk}} = 0.435$ for young spiral discs and $y_{\text{ETG}} = 0.854$ for older elliptical and spheroidal galaxies.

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
| SDSS cluster weak lensing | 560 stacked radial bins | Median M/L of 235 vs mild 2 to 3 times boost | Open tension |

The SPARC sample establishes the core behaviour of spiral discs across five fold cross validation, while leave one out cross validation on early type galaxies supports the higher mass to light ratio of $0.854$ for older stellar populations. On independent tests, the frozen equation predicts the flat outer speeds of 15 well inclined LITTLE THINGS dwarf galaxies to within 14.96 km/s and passes 95.16% of 289 galaxies drawn from the 568 galaxy AWES HI survey, with an overshoot error of just 5.54 km/s. Earlier in the programme, we also tested whether adjusting mass to light ratios linearly with gas metallicity improved THINGS galaxy predictions, but out of sample errors worsened by 4.96 km/s and that idea was rejected.

In the Solar System, exponential screening keeps the anomalous quadrupole moment at Saturn more than 67,000 times below the tightest Cassini and DE440 tracking limits. On larger scales, the relativistic action honours the GW170817 gravitational wave speed limit, and strong lensing velocity dispersions from SLACS closely match stellar velocity dispersions with a ratio near $0.989$, right where $\gamma = 1$ predicts. Where the model struggles is in massive galaxy clusters, where stacked SDSS weak lensing points to far higher mass to light ratios than our current baseline produces.

## 4. What Changed and Latest Progress

Through 18 analysed cycles and the most recent automated discovery runs up to Cycle 23 on 28 November 2026, version 1.0 of the equation has remained completely unchanged. Every live Python benchmark gate stayed green, and no proposed amendment earned an upgrade. Rather than forcing speculative changes onto incomplete catalogues, the pipeline held the baseline firm across every recent test.

Cycles 18, 20, and 22 focused on galaxy rotation curves across extreme and contrasting regimes. Cycle 18 examined 26 low surface brightness galaxies from de Blok and collaborators, where accelerations sit well below $g_\dagger$ and the echo term dominates. For galaxies with complete star and gas decompositions, such as NGC 1560, UGC 4325, and NGC 4395, the universal spiral disc ratio of $0.435$ reproduced flat outer speeds without dark matter fits. However, missing gas profiles at 117 radii, missing stellar decompositions at 177 radii, and larger uncertainties in optical R band photometry prevented a full sample evaluation. Cycle 20 inspected long slit spectra for 10 high surface brightness spiral galaxies, and Cycle 22 examined optical kinematics of the giant low surface brightness galaxy UGC 1378. Notably, UGC 1378 exhibits an old, metal rich inner bulge aged 8 to 10 billion years embedded inside a younger, metal poor outer disc aged 2 to 5 billion years, aligning well with our two fixed mass to light ratios. Because neither Cycle 20 nor Cycle 22 included the distances, inclinations, or radial HI gas profiles required to compute baryonic speeds cleanly, both held the baseline.

Cycles 19, 21, and 23 shifted attention to galaxy cluster lensing and cluster mass catalogues. Cycle 19 analysed 560 stacked weak lensing bins from the SDSS cluster survey, showing that effective mass to light ratios rise from modest values inside the central galaxy core to a median of 235 across the main cluster body between 1 and 10 Mpc/h. Under our frozen parameters, the echo generates only a 2 to 3 times boost over baryons on cluster scales, signalling a likely shortfall unless cluster gas masses are larger or a macro scale boost is needed. Missing X-ray gas measurements in the SDSS table blocked a direct test, forcing a hold. Cycle 21 reviewed 136 XXL galaxy clusters and Cycle 23 ingested 457 eFEDS clusters and groups, but both tables listed summary total masses without resolved gas, star, or radial shear profiles, leaving the cluster scale multiplier at $1.0$ and the macro boundary at $200.0\text{ kpc}$ untouched.

## 5. Open Questions and Next Steps

Three major pieces of physics remain unproven and mark the boundaries of what version 1.0 can claim today.

First is full galaxy cluster dynamics. Stacked weak lensing from SDSS hints that clusters bend light more strongly than our current baseline predicts, yet we cannot constrain the cluster scale multiplier or test the 200 kpc outer boundary without catalogues that pair radial weak lensing shear with resolved X-ray gas and stellar mass profiles.

Second is detailed gravitational lensing across the screening transition. Earlier strong lensing catalogues such as SLACS V and SLACS VIII confirmed general consistency with $\gamma = 1$, but lacked either near infrared stellar masses or Einstein radii. Testing the exact shape of the screening curve in massive elliptical galaxies still requires complete lensing and infrared datasets.

Third is the early universe. While the relativistic action satisfies gravitational wave speed limits and Solar System tracking bounds, we are still developing the dust like vector and scalar mode $K(Q)$ needed to reproduce the acoustic peaks of the Cosmic Microwave Background.

To break the bottleneck on galaxy kinematics while pursuing better cluster data, the automated search queue is targeting complete HI rotation curves and mass models for dwarf and low surface brightness galaxies, updated LITTLE THINGS kinematics, Fabry Perot H-alpha velocity maps from surveys such as GHASP, and planetary nebulae kinematics that trace gravity far into the outer halos of early type galaxies.
