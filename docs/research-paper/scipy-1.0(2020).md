# SciPy 1.0: Fundamental Algorithms for Scientific Computing in Python: Detailed Notes

**Authors:** Pauli Virtanen, Ralf Gommers, Travis E. Oliphant, Matt Haberland, Tyler Reddy, David Cournapeau, Evgeni Burovski, Pearu Peterson, Warren Weckesser, Stéfan J. van der Walt, K. Jarrod Millman, Charles R. Harris and many others, plus the "SciPy 1.0 Contributors" group
**Published in:** *Nature Methods*, Vol 17, March 2020, pp. 261-272 (Perspective article, open access)
**DOI:** https://doi.org/10.1038/s41592-019-0686-2
**Received:** 28 July 2019. **Accepted:** 14 November 2019. **Published online:** 3 February 2020.

**How it fits with your other two papers:**

| Paper | Role |
|---|---|
| NumPy array (2011) | How the array works inside |
| Array programming with NumPy (2020) | NumPy's role and the ecosystem |
| **SciPy 1.0 (this one)** | **The algorithms library built on top of NumPy**, plus how the project is run |

---

## 0. One-Paragraph Summary

SciPy is the Python library of **fundamental numerical algorithms**: optimization, integration, interpolation, linear algebra, statistics, signal and image processing, sparse matrices, k-d trees and more. It is built **on top of NumPy** and is itself the base for libraries like scikit-learn and scikit-image. It started in 2001 as a student-driven, almost unfunded project and became a de facto standard, with 600+ code contributors, 100,000+ dependent repositories and millions of downloads per year. The paper covers its **history, scope and design choices, key technical improvements of the three years before 1.0, testing and benchmarking, and how the community and project are organized**.

---

## 1. Page 1: Abstract and Introduction

### 1.1 What SciPy is
- A library of **numerical routines** for Python: "fundamental building blocks for modeling and solving scientific problems."
- Algorithms for: **optimization, integration, interpolation, eigenvalue problems, algebraic equations, differential equations** and more.
- Also **specialized data structures**: sparse matrices and k-dimensional (k-d) trees.
- **Built on NumPy**, which provides the arrays and fast numerical routines.
- **Foundation for** higher-level libraries such as **scikit-learn** and **scikit-image**.

### 1.2 Who relies on it
- Published scripts used to analyze **gravitational waves** import several SciPy subpackages.
- The **M87 black hole imaging project** cites SciPy.

### 1.3 Version 1.0
- "1.0" traditionally means the **API is mature enough to trust in production pipelines**.
- But the version number "belies the history": SciPy was already a standard long before 1.0.

### 1.4 The surprising origin story
- Started in **2001** with **little funding**, written mainly by **graduate students**, many without computer science training, often **without their advisors' blessing**.
- It was "preposterous" to think such "rogue" student programmers could challenge a research-software world backed by **millions in funding** and **hundreds of highly qualified engineers**. (The paper's references hint at commercial packages such as MATLAB.)
- What made it work: the **philosophy of a fully open tool stack** plus **an excited, friendly community with a singular focus**.
- Result: not just the library but a whole **ecosystem** of related packages and community events (conferences).
- Ecosystem packages share **high standards** of implementation, documentation and testing, and a culture eager to adopt better practices.

### 1.5 Abstract numbers
- Since its first release in **2001**.
- **600+ unique code contributors**.
- **Thousands of dependent packages**.
- **100,000+ dependent repositories**.
- **Millions of downloads per year**.

---

## 2. Pages 2 and 4: Background and History

### 2.1 Why Python for science
- Python: interpreted, high-level, general-purpose, designed by **Guido van Rossum in the late 1980s**, with a dynamic type system and emphasis on readability and rapid prototyping.
- Originally it had **no special support for scientific data or algorithms**.
- Scientists liked it because it can **wrap C and Fortran libraries** and drive them **interactively**, without worrying about low-level things like memory management.

### 2.2 Key philosophical point
> Instead of adding general features to a language designed for numerical computing, **scientific features were added to a general-purpose language**.

Why this helps:
1. It **broadens the scope** of problems that can be solved easily.
2. It **expands the sources of data** that are easy to access.
3. It **increases the size of the community** that develops code.

### 2.3 Timeline of milestones

| Year | Event |
|---|---|
| **1995** | **Jim Hugunin** (MIT grad student) writes the first message on the new **Matrix-SIG** mailing list asking for a basic matrix object so numeric libraries can interoperate. Conversations with Jim Fulton, Paul Dubois, Konrad Hinsen and Guido van Rossum lead to the **Numeric** package. |
| **Late 1990s** | Calls for a full scientific environment. **Travis Oliphant** (PhD student at Mayo Clinic) releases packages on top of Numeric: signal processing, special functions, sparse matrices, quadrature, optimization, FFT. One was **Multipack**, wrapping Fortran and C libraries for nonlinear equations, least squares, differential equations and spline fitting. |
| Around then | **Robert Kern** (undergraduate) gives Windows compile instructions. **Pearu Peterson** releases **F2PY** (Python to Fortran binding tool) and linear algebra and interpolation modules. **Eric Jones** writes a parallel job scheduler and genetic optimizer. **Gary Strangman** publishes statistics routines. |
| **2001** | **Eric Jones and Travis Vaught found Enthought** (Austin, Texas) and create the **SciPy project** to subsume all these packages. Website and code repository in **February**, mailing list in **June**, **first release (SciPy 0.1) on 20 August 2001**, first documentation in **September**. |
| **2002** | **First SciPy workshop** at Caltech: two days, single track, **50 participants**. |
| **Early 2000s** | **Paul Dubois (LLNL)** takes over Numeric maintenance and funds its manual. **STScI** (Hubble operations) replaces its custom scripting language with Python. Numeric struggled with big images, so **NumArray** was written, but it was slow for small arrays, which split the community. |
| **2005** | Travis Oliphant combines the best of Numeric and NumArray into **NumPy**. |
| **October 2006** | **NumPy 1.0** released, reuniting the community. |

### 2.4 Box 1: the SciPy 0.1 release announcement (20 Aug 2001)
The first module set already included:
- Special functions (Bessel, Hankel, Airy and others)
- Signal and image processing
- 2D plotting
- Integration
- ODE solvers
- Optimization (simplex, BFGS, Newton-CG and others)
- Genetic algorithms
- Numeric to C++ expression compiler
- Parallel programming tools
- Splines and interpolation

### 2.5 SciPy matures (mid-to-late 2000s)
- **Scope narrowed**, but the **ecosystem widened** through **scikits**: complementary libraries developed outside SciPy so experimental ideas can move faster while keeping the same style (for example scikit-learn, scikit-image).
- Tooling, development, documentation and releases became **more professional**.

**Documentation story:**
- 2006: *Guide to NumPy* released.
- 2007: **Sphinx** renders HTML and PDF docs from docstrings.
- 2008: **pydocweb** allows wiki-style collaborative documentation.
- The **SciPy Documentation Project** offered **t-shirts** to contributors for good text. Over **75 people** contributed, producing an **884-page manual**.

**Community and conferences:**
- Workshops grew from a small core-developer gathering into an international conference, with keynote speakers from outside: Guido van Rossum (2006), Ivan Krstić of One Laptop per Child (2007), Alex Martelli of Google (2008), Peter Norvig (2009).
- By 2010 the US SciPy conference had multiple tracks. Satellites: **EuroSciPy (since 2008)**, **SciPy India (since 2009)**.
- 2007: IEEE *Computing in Science and Engineering* special issue on Python in science. March/April 2011: *Python for Scientists and Engineers* special issue (the NumPy array paper, Cython and Mayavi were in it).
- 2015: *Frontiers in Neuroinformatics* published a 25-article collection, *Python in Neuroscience*.

### 2.6 SciPy today (as of February 2019)
- Nearly **600,000 lines** of open-source code.
- **16 subpackages** (see Box 2 below).
- Developed mainly on **GitHub**.
- **110,000+ GitHub repositories** and **6,500 packages** depend on it.

### 2.7 Fig. 1: milestones from 2001 to 1.0

| Year | Milestone |
|---|---|
| 2001 | SciPy 0.1 released |
| 2005 | Transition to NumPy |
| 2007 | Creation of SciKits |
| 2008 | First Cython code, `scipy.spatial` |
| 2010 | Move to 6-month release cycles |
| 2011 | Development moves to GitHub |
| 2012 | `scipy.sparse.csgraph`, `scipy.optimize.minimize` |
| 2013 | Continuous integration with TravisCI |
| 2015 | Cython interface for BLAS/LAPACK |
| 2017 | **SciPy 1.0 released** |

---

## 3. Page 3: Box 2, Package Organization (The 16 Subpackages)

The library has **16 subpackages**, covering: **mathematical building blocks** (linear algebra, FFT, special functions), **data structures** (sparse matrices, k-d trees), **algorithms** (optimization, integration, clustering, interpolation, graph algorithms, computational geometry) and **higher-level data analysis** (signal and image processing, statistics).

| Subpackage | What it does |
|---|---|
| **cluster** | `cluster.vq`: vector quantization and **k-means**. `cluster.hierarchy`: hierarchical and agglomerative clustering |
| **constants** | Physical and mathematical constants (CODATA recommended values) |
| **fftpack** | Fast Fourier Transform, discrete sine and cosine transforms, pseudo-differential operators |
| **integrate** | Single and multiple definite integrals; **ODE solvers** (initial value and two-point boundary value problems) |
| **interpolate** | Splines, 1D and multi-D interpolation, Lagrange and Taylor polynomial interpolators, FITPACK wrappers |
| **io** | Read and write MATLAB, IDL, Matrix Market, Fortran, NetCDF, Harwell-Boeing, WAV and ARFF files |
| **linalg** | Trace, determinant, norm, condition number; solve `Ax = b`; structured-matrix solvers (Toeplitz, circulant, triangular); least squares, pseudo-inverse; eigenvalues and eigenvectors; decompositions (Cholesky, Schur, Hessenberg, LU, LDLᵀ, QR, QZ, singular value, polar); special matrices (diagonal, Toeplitz, Hankel, companion, Hilbert) |
| **ndimage** | Multi-dimensional **image processing**: convolution, Gaussian, median and Sobel filters, interpolation, region labeling, mathematical morphology |
| **misc** | Leftover functions; being **deprecated or relocated** |
| **odr** | Orthogonal distance regression (wraps Fortran ODRPACK) |
| **optimize** | Simplex and interior-point **linear programming**, many **nonlinear minimization** algorithms, least-squares curve fitting, root finding |
| **signal** | Convolution, correlation, splines, filter design, linear systems, waveform generation, window functions, wavelets, peak finding, spectral analysis |
| **sparse** | Several **sparse matrix formats**. `sparse.linalg`: solvers, eigenvalues, SVD, LU. `sparse.csgraph`: graph algorithms (connected components, shortest path, minimum spanning tree) |
| **spatial** | **k-d tree**, Delaunay triangulation, convex hulls, Voronoi diagrams. `spatial.distance`: many distance functions and pairwise distances |
| **special** | Classical special functions (Airy, Bessel), orthogonal polynomials, Gamma function, PDF/CDF/quantile functions, information theory, `comb` and `factorial`. The paper says "simply **useful functions**" is a better name |
| **stats** | Many continuous and discrete **distributions** (PDF/PMF, CDF, moments, random variates), **statistical tests** (t-test, Kolmogorov-Smirnov), **correlation** (Pearson r, Kendall τ, Spearman ρ), descriptive statistics, kernel density estimation, Box-Cox transform |

---

## 4. Page 4-5: Architecture and Implementation Choices

### 4.1 Project scope
- SciPy provides **fundamental algorithms for scientific computing**.
- The scope comes from the **GAMS** classification system (Guide to Available Mathematical Software).
- **Slow-moving areas** (for example linear algebra): aim for **complete coverage**.
- **Other areas:** provide **fundamental building blocks** and work well with specialized packages.

**Who covers what (division of labour):**

| Topic | SciPy provides | Specialized package |
|---|---|---|
| Statistics | Textbook level: distributions, tests, correlations | **Statsmodels** (advanced estimators and inference) |
| Machine learning | n/a | **scikit-learn** |
| Bayesian | n/a | **PyMC3, emcee, PyStan** |
| Image processing | `ndimage` | **scikit-image** |
| Symbolic math | n/a | **SymPy** |
| Graphs and networks | `sparse.csgraph`, `spatial` basics | **NetworkX** |

### 4.2 Criteria for including new functionality
1. The algorithm is **relevant to multiple fields of science**.
2. The algorithm is **demonstrably important**, for example classic enough to be in textbooks, or based on a **peer-reviewed article with many citations**.

### 4.3 Architectural scope
- Matches NumPy's: **in-memory computing on a single machine**.
- **Distributed computing and GPUs were explicitly out of scope at 1.0**, but this was revised in the roadmap (see Discussion).

### 4.4 Language choices
SciPy is about: **50% Python, 25% Fortran, 20% C, 3% Cython, 2% C++** (plus a bit of TeX, Matlab, shell, Make). Measured with GitHub's `linguist` library.

**Wrapped Fortran libraries (field-tested for decades):**

| Library | Used for |
|---|---|
| QUADPACK | Numerical integration |
| ODEPACK | Initial value problems (ODEs) |
| FITPACK | Curve fitting and splines |
| ODRPACK | Orthogonal distance regression |
| MINPACK | Least-squares minimization |
| FFTPACK | Fourier transforms |
| ARPACK | Eigenvalue problems |
| Algorithm 644 | Bessel functions |
| CDFLIB | Cumulative distribution functions |

**Wrapped C libraries:** **trlib** (optimization), **SuperLU** (sparse linear systems), **Qhull** (computational geometry), **Cephes** (special functions).

**Cython:** "a creole language that mixes the best parts of Python and lower-level C/C++." Used as **glue** between low-level libraries and Python, and for **speeding up inner loops** with static typing.

### 4.5 Preference order for new code
**Python first.** If Python is too slow: **Cython, then C, then C++, then Fortran.**

**Why this order? Maintainability.**
- Cython has the highest abstraction level and most Python developers understand it.
- C is widely known and easier for the core team to manage than C++ and especially Fortran.

### 4.6 New technologies
- SciPy sits near the foundation, so **adopting new languages or major dependencies is unlikely**. Choices are driven by **long-term stability**.
- **GPU acceleration, transpilers and JIT compilers (for example Numba)** are powerful but traditionally outside the main library's remit.
- Still, SciPy increased compatibility efforts. Its full test suite **passed with the PyPy JIT compiler** at the 1.0 release.

### 4.7 API and ABI evolution
- The API has about **1,500 functions and classes**.
- **Policy:** new functionality can be added. Removing or changing existing functionality is allowed **only if the benefits exceed the (often significant) costs to users, and only after clear deprecation warnings for at least one year**.
- Backward-compatibility breaks are **strongly discouraged**.
- SciPy also has **C and Cython interfaces**, so the **ABI (application binary interface)** matters too. It has been stable for a long time and evolves only in a backward-compatible way.

---

## 5. Pages 5-7: Key Technical Improvements (Three Years Before 1.0)

### 5.1 Sparse matrices (`scipy.sparse`)
- Offers **seven sparse formats**. The most important are **CSR** (compressed sparse row) and **CSC** (compressed sparse column), which give **fast major-axis indexing and fast matrix-vector multiplication**.
- Internals were **rewritten**; iterating and slicing of CSR/CSC is **up to 35% faster**. COO/DIA to CSR/CSC conversion is also faster.
- **SuperLU** updated to version **5.2.1**.
- New: the **`@` matrix-multiplication operator**, `scipy.sparse.norm`, `scipy.sparse.random`. The API was brought closer to NumPy's.

### 5.2 cKDTree (`scipy.spatial`)
- A **space-partitioning structure** that organizes points in k-dimensional space.
- **Rewritten in C++** with templated classes. Added **periodic boundary conditions** (common in physical simulations).
- `query` (k-nearest-neighbour search) reimplemented in C++: removed memory leaks and **releases the GIL** (global interpreter lock) so **multiple threads** can be used. Asymptotic complexity is roughly **log-linear**, unchanged.
- **2015: `sparse_distance_matrix`** builds approximate sparse distance matrices between KDTree objects, ignoring distances above a user-given limit. Supports any **Minkowski p-norm (1 to infinity)**. Returns a **DOK (dictionary of keys)** sparse matrix by default. DOK assembly can be **about 7 times faster** than building in CSR, and lookups are amortized constant time. It converts easily to CSR, CSC or COO.
- **2015:** the **dual-tree counting algorithm** now supports **weights**, needed for example for **galaxy correlation functions**.

### 5.3 Unified bindings to compiled code
**`LowLevelCallable` (since SciPy 0.19):**
- Wrap a low-level function so calling compiled C functions (made with Numba or Cython) from Python has **less overhead**.
- Supports **PyCapsule**, **ctypes** function pointers and **cffi** function pointers.
- `scipy.LowLevelCallable.from_cython` can generate a callback automatically from a Cython module.

**Cython bindings for BLAS, LAPACK and special:**
- Cython wrappers for many **BLAS/LAPACK** routines (added **2015**) and `scipy.special` functions (added **2016**), found in `scipy.linalg.cython_blas`, `scipy.linalg.cython_lapack`, `scipy.special.cython_special`.
- Calling these directly from Cython avoids Python call overhead, giving **gains of one or two orders of magnitude** in many cases.
- They can be used **without linking** to the wrapped libraries and **without a Fortran compiler**, avoiding Fortran ABI and name-mangling headaches.
- Most wrappers are **auto-generated** (types parsed from BLAS/LAPACK sources using F2PY, stored in a data file, read at build time) for correctness and easy maintenance.
- SciPy can be built with LAPACK **3.4.0 or later**, so wrappers exist only for routines with a consistent interface across versions.

### 5.4 Numerical optimization (`scipy.optimize`)

#### a) Linear programming
- New **interior-point** solver: `linprog(method='interior-point')`, released with SciPy 1.0.
- Implements the core algorithm of the commercial solver **MOSEK**. It solves **all 90+ NETLIB LP benchmark problems** tested.
- Uses a **homogeneous self-dual formulation**, which gives **certificates of infeasibility or unboundedness**.
- A **presolve** step solves trivial problems and simplifies others (bound tightening, removal of fixed variables) and removes redundant equality constraints to avoid singular matrices.
- The main solver is **pure Python** but uses **sparse matrices** and SciPy's compiled solvers, which is fast enough for **tens of thousands of variables and constraints**.

#### b) Nonlinear local minimization (`minimize`)
`minimize` is a **unified interface** to local minimizers. **Four new unconstrained methods** were added: **dogleg, trust-ncg, trust-exact, trust-krylov**.

- All four are **trust-region methods**: build a local model from first and second derivatives, find the best point inside a "trust region", and iterate.
- **trust-exact:** solves the subproblem almost exactly, fast convergence, but must **store and factor the Hessian** each iteration, which may rule out large problems (**1,000 or more variables**).
- **trust-ncg and trust-krylov:** don't store or factor the Hessian explicitly, so they suit **large-scale** problems.

**Table 1 (simplified):** the 13 methods in `minimize`

| Method | Added in | Globalization | Constraints |
|---|---|---|---|
| Nelder-Mead | 0.6 or earlier | Neither (derivative-free) | none |
| Powell | 0.6 or earlier | Line search | none |
| COBYLA | 0.6 or earlier | Trust region | inequality |
| CG | 0.6 or earlier | Line search | none |
| BFGS | 0.6 or earlier | Line search | none |
| L-BFGS-B | 0.6 or earlier | Line search | bounds |
| SLSQP | 0.9 | Line search | bounds, equality, inequality |
| TNC | 0.6 or earlier | Line search | bounds |
| Newton-CG | 0.6 or earlier | Line search | none |
| dogleg | 0.13 | Trust region | none |
| trust-ncg | 0.13 | Trust region | none |
| trust-exact | 0.19 | Trust region | none |
| trust-krylov | 1.0 | Trust region | none |

The full table in the paper also lists whether each method wraps compiled code, needs first or second derivatives, factorizes the Hessian iteratively, its local convergence rate (linear L, superlinear S, quadratic Q) and global convergence guarantee (to a stationary point, **not necessarily a global minimum**). Check the original table for those columns. It shows "the level of completeness SciPy aims for when covering a numerical method."

#### c) Global minimization
- `minimize` can return **any local minimum**, so some problems need a **global** optimizer.
- New: **`scipy.optimize.differential_evolution`**, a **stochastic** global optimizer. It evolves a **population** of candidate solutions: trial candidates are made by combining existing ones, and the population updates when a trial is better.
- The benchmark suite gained **196 global optimization problems** to track solver performance over time.

### 5.5 Statistical distributions (`scipy.stats`)
- **100+ distributions: 96 continuous, 13 discrete (univariate), plus 10 multivariate.**
- A **consistent framework**: sample random variates, evaluate CDF and PDF, fit parameters for **every** distribution.
- Each distribution uses specific code (closed-form CDF, sampling algorithm) if available. Otherwise **generic fallbacks** are used (for example numerically integrating the PDF to get the CDF).
- New: **`rv_histogram`** (histogram-based distribution) and **`multinomial`** (used for example in natural language processing).

### 5.6 Polynomial interpolators (`scipy.interpolate`)
**Problem:** SciPy relied on the monolithic Fortran **FITPACK** (P. Dierckx), whose design and API limited users and developers.

**Solution: a modular, layered design** over several releases.

| Layer | Classes | Notes |
|---|---|---|
| **Lowest level** (piecewise polynomials) | **PPoly** (0.13), **BPoly** (0.13), **BSpline** (0.19) | Efficient vectorized evaluation, differentiation, integration, root-finding |
| **Next layer** (ways to interpolate data) | **CubicSpline** (0.18), **Akima1DInterpolator**, **PCHIPInterpolator** | CubicSpline = twice-differentiable piecewise cubic. Akima and PCHIP = C¹ continuous, **monotone, shape-preserving** |

- **PPoly:** piecewise polynomials in the **power basis** (breakpoints and coefficients per interval).
- **BPoly:** same in the **Bernstein basis** (good for Bézier curves).
- **BSpline:** linear combinations of **B-spline basis elements**.

---

## 6. Pages 7-8: Test and Benchmark Suite

### 6.1 Test suite
- **Test-driven development** is described as a way to "manage fear and uncertainty when making code changes."
- Many small executable tests verify intended behaviour. The set of them is the **test suite**.
- **Continuous integration (CI):** every proposed contribution is temporarily merged with master and the whole test suite runs. **All tests must pass** before it is permanently merged.
- CI runs on **POSIX (Travis CI)** and **Windows 32/64-bit (AppVeyor)**, tests **Python 2.7, 3.4, 3.5, 3.6**, and does **linting** (`pyflakes`, `pycodestyle`).
- **13,000+ unit tests**, written for **pytest**.
- Docs are built and published automatically by **CircleCI** to check documentation changes.

**Coverage at SciPy 1.0:**

| Code type | Coverage | Tool |
|---|---|---|
| **Python** | **87%** | `pytest-cov` |
| **Compiled (C, C++, Fortran)** | **45%** | `gcov` |

**Why 45% is not as bad as it sounds:**
1. It includes **reputable vendor code** whose original libraries are already well tested.
2. It includes **generated code**, where full coverage is impractical.
3. It includes **deprecated code**, which does not need tests.

**Fig. 2:** Lines of code over versions (v0.12.1 up to v1.0.0), split into Python and compiled, covered and uncovered. Both grew over time, **except a drop of about 61,000 lines of compiled code in v0.14**. Covered lines also increased.

### 6.2 Benchmark suite
- Unit tests check correctness. **Benchmarks check that performance improves over time.**
- Since **February 2015** SciPy has used **Airspeed Velocity (`asv`)**. The `run.py` script wraps it so results can be produced with one console command.

**Fig. 3: `cKDTree.query` over about nine years**
- Benchmark: build a k-d tree from uniformly random points in an **m-dimensional unit hypercube** (m = 3, 8, 16), then find the nearest neighbour for each of **1,000 query points**.
- Big speed jumps happened when cKDTree was **fully Cythonized** and again when **rewritten in C++**.

---

## 7. Pages 8-9: Project Organization and Community

### 7.1 Governance
- Official **governance document adopted 3 August 2017**.
- **Steering council** (currently **18 members**) oversees daily development. Members have commit rights but are expected to merge changes **only when there are no substantive community objections**.
- **Chair:** Ralf Gommers. He starts **biannual technical reviews** of project direction.
- **Benevolent dictator for life (BDFL):** Pauli Virtanen. Has overruling authority but is expected to act in good faith and **only when the council cannot reach agreement**.

### 7.2 Code of conduct (approved 24 October 2017)
Five guidelines:
1. **Be open** to everyone participating.
2. **Be empathetic and patient** in resolving conflicts.
3. **Be collaborative**: we depend on each other.
4. **Be inquisitive**: early identification of issues prevents serious consequences.
5. **Be careful with wording.**

There is a **code of conduct committee** for handling reports. The diversity statement "welcomes and encourages participation by everyone."

### 7.3 Maintainers and contributors
- About **100 unique contributors per 6-month release cycle**.
- **15 active volunteer maintainers**: they review others' contributions and do everything else needed to keep the project moving. Selected **on a rolling basis** from contributors with a history of high-quality work. Anyone can become one.

### 7.4 Funding
- Development cost estimated at **over 10 million dollars** (Open Hub).
- But the project is **largely unfunded**, built by **graduate students, faculty and industry people in their free time**.
- Small funding helped: sponsored meetings, **Google Summer of Code**, early teaching-grant money for documentation.
- Funding from national agencies, foundations and industry is **"not commensurate"** with how much important software relies on SciPy.

### 7.5 Downstream projects
- Domain libraries build on SciPy and feed improvements back. Example: SciPy and **Astropy** share core contributors, and practices flow both ways.
- **`binned_statistic`** started in an Astropy-affiliated package and was then moved into SciPy.
- Conclusion: SciPy acts as a **catalyst for cross-fertilization** in the Python scientific community.

---

## 8. Page 9: Discussion

### 8.1 Usage statistics (around 2018)
- **14-27 May 2018:** about **20,000 unique visitors** to the GitHub source site, **721 clones**.
- **610 unique code contributors** at that time, **19,000+ commits**.
- **2017 downloads:** **13,096,468 from PyPI** and **5,776,017 from conda** (lower bounds, since there are other install methods).
- The SciPy website, the default citation before this paper, was **cited 3,000+ times**.
- Credibility signals:
  - Used by the **LIGO-Virgo** collaboration (gravitational waves).
  - **Shipped with macOS** and in the **Intel Distribution for Python**.
  - Used by **47% of all machine learning projects on GitHub**.

### 8.2 The roadmap (Table 2)
After 1.0, planned work includes:

| Subpackage | Planned change |
|---|---|
| optimize | A few more high-quality global optimizers |
| fftpack, linalg | Reduce overlap with NumPy equivalents |
| interpolate | New spline fitting and arithmetic, tensor-product splines, non-uniform rational B-splines, mesh refinement |
| signal | Migrate spline functionality to interpolate; update second-order sections |
| linalg | Support a more recent LAPACK |
| ndimage | Clarify the "data point" coordinate model, add wrapping modes |
| sparse | Incorporate **sparse arrays** from the Sparse package |
| sparse.linalg | Add **PROPACK** wrappers for faster SVD |
| spatial | Add **quaternion rotation** support |
| special | Better precision for hypergeometric, parabolic cylinder and spheroidal wave functions |

### 8.3 Other improvements wanted
- More **tutorials** (currently 15 sections).
- **Modernize low-level Cython code**, for example migrate to **typed memoryviews** for NumPy arrays.

### 8.4 Challenges
**1. Keeping developers.** Too much turnover loses institutional memory, causes repeated mistakes, inconsistent APIs and drifting scope. SciPy has a mix of an **"old guard"** (the BDFL has been with the project 10+ years, the council chair is nearing 11 years, about six more active developers for 5+ years) and many new contributors.

**2. GPUs and distributed computing** without disrupting the heavily used API. The approach is still unclear, but there is already an **experimental multi-backend design in the new `scipy.fft`** (for example GPU data structures), to be described in a future report.

### 8.5 Availability
- Source code: https://github.com/scipy/scipy
- Raw data for Fig. 2: `tylerjereddy/scipy-cov-track`. Fig. 3: `scipy/scipy-articles` (asv benchmark folder).
- *Note:* the last pages of the PDF are the Nature Research **Reporting Summary** form, which is administrative (not scientific content), so it isn't summarized here.

---

## 9. Quick Revision Sheet

### Key terms

| Term | Meaning |
|---|---|
| **SciPy** | Python library of fundamental scientific algorithms, built on NumPy |
| **Numeric / NumArray / NumPy** | The array packages: Numeric (small arrays), NumArray (large arrays), NumPy (best of both, 2005) |
| **F2PY** | Tool to connect Python and Fortran |
| **Scikits** | Add-on packages outside SciPy for faster experimentation |
| **CSR / CSC** | Compressed sparse row / column formats |
| **DOK** | Dictionary-of-keys sparse format, fast to build |
| **cKDTree** | C-implemented k-d tree for nearest-neighbour queries |
| **GIL** | Python's global interpreter lock, which blocks multithreading unless released |
| **LowLevelCallable** | Wrapper to call compiled C functions with little overhead |
| **BLAS / LAPACK** | Standard low-level linear algebra libraries |
| **Trust-region method** | Optimizer that builds a local model and optimizes within a trusted neighbourhood |
| **Differential evolution** | Stochastic population-based global optimizer |
| **Interior-point method** | LP algorithm moving through the interior of the feasible region |
| **PPoly / BPoly / BSpline** | Power-basis / Bernstein-basis piecewise polynomials / B-spline curves |
| **CI** | Continuous integration: tests run on every proposed change |
| **BDFL** | Benevolent dictator for life (Pauli Virtanen) |
| **API / ABI** | Source-level / binary-level interface |

### Key numbers

| Fact | Value |
|---|---|
| First release | 20 August 2001 (SciPy 0.1) |
| First workshop | 2002, Caltech, 50 participants |
| NumPy 1.0 | October 2006 |
| Lines of code (Feb 2019) | about 600,000 |
| Subpackages | 16 |
| API size | about 1,500 functions and classes |
| Language mix | 50% Python, 25% Fortran, 20% C, 3% Cython, 2% C++ |
| Unit tests | 13,000+ |
| Coverage at 1.0 | 87% Python, 45% compiled |
| Distributions in `stats` | 96 continuous + 13 discrete + 10 multivariate |
| Global-optimization benchmark problems | 196 |
| Deprecation period | at least 1 year |
| Docs project | 75+ contributors, 884 pages |
| Dependent repositories | 110,000+ (GitHub), 6,500+ packages |
| Downloads 2017 | about 13.1 million (PyPI) + 5.8 million (conda) |
| Steering council / maintainers | 18 / 15 |
| Cost estimate | over 10 million dollars |

### Five big ideas of the paper
1. SciPy grew from **volunteer and student effort** into **core scientific infrastructure**.
2. Its scope: **fundamental, widely relevant, demonstrably important algorithms**; specialized work goes to other packages.
3. Pragmatic implementation: wrap **proven Fortran/C libraries**, use **Cython** as glue, and prefer **Python → Cython → C → C++ → Fortran** for new code.
4. **Stability first:** one-year deprecation, stable API and ABI, 13,000+ tests, continuous integration and benchmarking.
5. Sustainability is the main challenge: **funding, developer retention** and adapting to **GPUs and distributed computing**.

---

## 10. Self-Test Questions

1. In what year was SciPy started, and who founded the company that launched it?
2. What problem did Numeric have, and what problem did NumArray have?
3. Name five of SciPy's 16 subpackages and what each does.
4. What criteria decide whether a new algorithm gets into SciPy?
5. What is SciPy's order of preference for implementing performance-critical code, and why?
6. What is SciPy's policy for removing or changing an existing API?
7. Why is the DOK format useful in `sparse_distance_matrix`?
8. What two things did the C++ rewrite of `cKDTree.query` change (besides speed)?
9. What is `LowLevelCallable` for?
10. Which interior-point solver's algorithm does `linprog(method='interior-point')` implement, and what special certificates does it give?
11. Why are trust-ncg and trust-krylov better for large problems than trust-exact?
12. What is the difference between `minimize` and `differential_evolution`?
13. Describe the two-layer design of the new polynomial interpolators.
14. Why is the 45% coverage for compiled code less alarming than it looks?
15. What are the roles of the steering council and the BDFL?
16. What two big challenges do the authors discuss at the end?

<details>
<summary>Answers</summary>

1. 2001; Enthought was founded by Eric Jones and Travis Vaught.
2. Numeric was good for small arrays but not for large images; NumArray handled large data but was inefficient for small arrays. NumPy (2005) combined both strengths.
3. For example: `linalg` (linear algebra), `optimize` (minimization, root finding, LP), `integrate` (integrals, ODEs), `stats` (distributions and tests), `sparse` (sparse matrices), `spatial` (k-d trees, hulls), `signal`, `ndimage`, `fftpack`, `interpolate`.
4. Relevance to multiple scientific fields, and demonstrated importance (textbook-classic or a well-cited peer-reviewed paper).
5. Python first; if too slow, Cython, then C, C++, Fortran. Reason: maintainability (Cython highest abstraction, C easier for the team than C++/Fortran).
6. New functionality may be added; removing or changing existing functionality only if benefits exceed costs and only after clear deprecation warnings for at least a year.
7. A DOK matrix is very efficient for construction (about 7x faster than building CSR), has amortized constant-time lookup, and converts easily to CSR/CSC/COO for fast arithmetic.
8. It removed memory leaks and released the GIL so multiple threads can be used (asymptotic complexity unchanged).
9. To wrap compiled low-level functions (from Numba, Cython, ctypes, cffi) so calling them from SciPy routines has less overhead.
10. MOSEK's core algorithm (homogeneous self-dual formulation); it provides certificates of infeasibility or unboundedness.
11. They do not need to store and factor the full Hessian explicitly; trust-exact does, which can be too costly for 1,000 or more variables.
12. `minimize` finds local minima (any local minimum); `differential_evolution` is a stochastic population-based global optimizer.
13. Bottom layer: classes for piecewise polynomials (PPoly, BPoly, BSpline). Upper layer: interpolation methods built on them (CubicSpline, Akima1DInterpolator, PCHIPInterpolator).
14. The figure includes vendor code (already well tested elsewhere), generated code (impractical to cover fully) and deprecated code (no tests needed).
15. The council oversees daily development, reviews contributions and merges only without substantive objections; the BDFL has final overruling authority when the council cannot agree.
16. Attracting and retaining developers, and accommodating GPU and distributed computing without breaking the existing API (with experimental multi-backend support in `scipy.fft`).

</details>

---

## 11. Practice Code (Modern SciPy) for the Main Features

```python
import numpy as np
from scipy import optimize, integrate, interpolate, stats, sparse, spatial, linalg

# 1. minimize: compare local methods on the Rosenbrock function
x0 = np.array([1.3, 0.7, 0.8, 1.9, 1.2])
for method in ["Nelder-Mead", "BFGS", "trust-ncg"]:
    kw = {}
    if method in ("BFGS", "trust-ncg"):
        kw["jac"] = optimize.rosen_der
    if method == "trust-ncg":
        kw["hess"] = optimize.rosen_hess
    res = optimize.minimize(optimize.rosen, x0, method=method, **kw)
    print(method, res.x.round(3), res.nfev)

# 2. Global optimization: differential evolution
bounds = [(-5, 5)] * 4
res = optimize.differential_evolution(optimize.rosen, bounds, seed=1)
print("DE:", res.x.round(3), res.fun)

# 3. Linear programming (modern default is HiGHS; the paper's interior-point was the 1.0 option)
c = [-1, 4]
A = [[-3, 1], [1, 2]]
b = [6, 4]
res = optimize.linprog(c, A_ub=A, b_ub=b, bounds=[(None, None), (-3, None)])
print("LP:", res.x, res.fun)

# 4. Integration and ODEs
val, err = integrate.quad(lambda x: np.exp(-x**2), -np.inf, np.inf)
print("Gaussian integral:", val, "~ sqrt(pi) =", np.sqrt(np.pi))
sol = integrate.solve_ivp(lambda t, y: -0.5 * y, (0, 10), [2.0], dense_output=True)
print("ODE y(10):", sol.sol(10)[0])

# 5. Interpolation: CubicSpline, PCHIP, Akima
x = np.linspace(0, 10, 11)
y = np.sin(x)
xs = np.linspace(0, 10, 200)
cs = interpolate.CubicSpline(x, y)
pchip = interpolate.PchipInterpolator(x, y)
akima = interpolate.Akima1DInterpolator(x, y)
print("splines at x=2.5:", cs(2.5), pchip(2.5), akima(2.5))

# 6. Sparse matrices: formats and the @ operator
A = sparse.random(1000, 1000, density=0.01, format="csr", random_state=0)
v = np.ones(1000)
print("CSR matvec:", (A @ v)[:3])
dok = sparse.dok_matrix((5, 5))
dok[0, 1] = 3.0           # DOK is cheap to build incrementally
print("DOK -> CSR:", dok.tocsr().nnz)

# 7. cKDTree: nearest neighbours, sparse distance matrix, periodic boundaries
pts = np.random.default_rng(0).random((1000, 3))
tree = spatial.cKDTree(pts)
dist, idx = tree.query(pts[:5], k=3)
sdm = tree.sparse_distance_matrix(tree, max_distance=0.1)   # DOK by default
ptree = spatial.cKDTree(pts, boxsize=1.0)                    # periodic box
print("neighbours:", idx[0], "| sparse pairs:", sdm.nnz)

# 8. stats: a distribution and a test
rv = stats.norm(loc=0, scale=1)
print("pdf/cdf:", rv.pdf(0), rv.cdf(1.96))
a = np.random.default_rng(1).normal(0.0, 1, 200)
b = np.random.default_rng(2).normal(0.3, 1, 200)
print("t-test:", stats.ttest_ind(a, b))
print("multinomial:", stats.multinomial(10, [0.2, 0.3, 0.5]).pmf([2, 3, 5]))

# 9. linalg: solve, decompose
M = np.array([[4., 1.], [2., 3.]])
print("solve:", linalg.solve(M, [1., 2.]))
print("eig:", linalg.eig(M)[0])
```

---

## 12. Reading Order for the Three Papers

| Order | Paper | You learn |
|---|---|---|
| 1 | *The NumPy array* (2011) | How arrays work in memory (strides, views, broadcasting) |
| 2 | *Array programming with NumPy* (2020) | NumPy's role and the array-protocol ecosystem |
| 3 | **SciPy 1.0 (2020)** | The algorithm layer on top, and how a major open-source project is built and sustained |

---

*Notes prepared from "SciPy 1.0: fundamental algorithms for scientific computing in Python" (Virtanen et al., Nature Methods 17, 261-272, 2020), licensed under CC BY 4.0. Table 1 is condensed; consult the original for all columns.*
