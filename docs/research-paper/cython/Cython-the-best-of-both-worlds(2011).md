# Cython: The Best of Both Worlds: Detailed Notes

**Authors:** Stefan Behnel (Senacor Technologies AG, Germany), Robert Bradshaw (Google, USA), Craig Citro (Google, USA), Lisandro Dalcin (National University of the Littoral, Argentina), Dag Sverre Seljebotn (University of Oslo, Norway), Kurt Smith (University of Wisconsin-Madison, USA)
**Published in:** *Computing in Science and Engineering* (IEEE), 2011 (the SciPy and NumPy papers cite it as vol. 13, pp. 31-39). This copy is the author version; the published version has editor's improvements.
**DOI:** 10.1109/MCSE.2010.118

**Where it fits in your reading list:** This is item 8 from my first list. It appeared in the **same CiSE special issue** as the 2011 NumPy array paper you already have notes on, and it is the "glue and speed" tool that the **SciPy 1.0** and **scikit-learn** papers keep mentioning. In the SciPy paper, the preferred order for fast code was Python, then **Cython**, then C, C++, Fortran. This paper explains why.

---

## 0. One-Paragraph Summary

Python is great for readable, fast-to-write science code, but **low-level numerical loops are very slow** because Python is so dynamic, and **wrapping existing C/C++/Fortran code is hard** because the Python/C API has a steep learning curve. **Cython** is an extension of Python that allows **explicit C type declarations** and is **compiled directly to C**. You write normal Python, add a few type annotations where it matters, and get **C speed** in your loops. Cython can also **call C and C++ libraries directly** (and Fortran through its sibling tool **Fwrap**). The paper shows the language by example, says **where Cython beats NumPy and where NumPy is enough**, and lists the limits (build step, parallelism, no templates).

---

## 1. Pages 1-2: Abstract and Introduction

### 1.1 The abstract in plain words
- Cython is "an extension to the Python language that allows **explicit type declarations** and is **compiled directly to C**."
- It solves two problems:
  1. **Python's large overhead for numerical loops.**
  2. **The difficulty of efficiently using existing C and Fortran code.**
- "The Cython language combines **the speed of C** with **the power and simplicity of the Python language**."

### 1.2 Why Python succeeded in science (two factors)
1. Python is **readable and concise**, so development is fast.
2. Python exposes its internals through the **Python/C API**, so you can **interface with C, C++ and Fortran** and write **critical sections in C** when speed matters.

### 1.3 The problem
- Python is "plenty fast for many tasks", but **low-level computational code in Python is slow**, mostly because of the **extremely dynamic nature** of the language. "Low-level computational loops are simply infeasible."
- **NumPy removes the need for many loops**, but "there are always going to be computations that can only be expressed well through looping constructs." Cython aims to be **a good companion to NumPy for those cases**.

### 1.3.1 Why not rewrite old code in Python?
- Large amounts of **well-tested Fortran and C** already exist. Rewriting them would be "a waste of our valuable resources."
- A big role of Python in science is **coupling existing components together**.
- **Example (SciPy in 2010):** it contained **over 200,000 lines of C++, 60,000 lines of C and 75,000 lines of Fortran**, versus **about 70,000 lines of Python**. (Compare the SciPy 1.0 paper, which gives a different language mix for 2019, with about 50% Python.)
- Wrapping used to be "the domain of Python experts", because the **Python/C API has a high learning curve**. That created "a sharp line between users (using Python) and developers (using C with the Python/C API)."

### 1.4 What Cython does about it
- It **compiles Python code (with some extensions) directly to C**, which is then compiled and linked against Python, ready to use from the interpreter.
- Using **C types**, you can embed **numerical loops running at C speed** directly in Python code.
- It **lowers the learning curve** for calling C, C++ and Fortran from Python: "any programmer with knowledge of both Python and C/C++/Fortran can easily use them together."

### 1.5 What the paper covers
- An overview of the **Cython language and compiler** through examples.
- **Guidelines on where Cython gives significantly higher performance than pure Python and NumPy**, and where **NumPy is a good choice by itself**.
- How the compiler speeds up Python code, and how it interacts with C code.
- **Fwrap**, a close relative of Cython that **automatically creates fast wrappers around Fortran code**.

---

## 2. Page 2: Relatives and Alternatives

### 2.1 Pyrex
- Cython is based on **Pyrex** by **Greg Ewing**; it has been "one of the more friendly 'forks' in open source."
- Differences: **Pyrex** aims at "a smooth blend of Python and C"; **Cython** focuses more on **preserving Python semantics** where it can, and has features for numerical computation not in Pyrex (in particular **fast NumPy array access**).
- The languages are **diverging**; for example, the syntax for calling **C++** differs because that feature was added long after the fork.

### 2.2 Other ways to include compiled code in Python

| Tool | Notes from the paper |
|---|---|
| **Weave, Instant** | Other projects for including compiled code |
| **SWIG** | Can **automatically wrap** C or C++ code; needs a compilation stage |
| **Cython** | Requires **redeclaring** the functions to wrap (like ctypes); needs a compilation stage |
| **ctypes** | Requires **redeclaration**; **no compilation stage**; but a **wrong declaration can cause unpredictable crashes without warning** |
| **Boost.Python** | You implement a Python module **in C++**; "depending on who you ask, either a great feature or a great disadvantage" |
| **F2PY** | Wraps Fortran (comes with NumPy) |
| **numexpr, Theano** | Specialized tools for **quickly evaluating numerical expressions** |

**Summary of the authors:** Cython is a **Swiss army knife**: it lacks the targeted functionality of specialized tools, but its **generality and versatility** let you use it "in almost any situation that requires going beyond pure Python code."

---

## 3. Pages 2-3: Cython at a Glance

### 3.1 What it is
- A programming language **based on Python**, **translated into C/C++**, and compiled into **binary extension modules** loadable in a normal Python session.
- It extends Python with **explicit type declarations of native C types**. You can annotate **attributes and function calls to be resolved at compile time** instead of runtime. With that extra information, Cython generates code that **sidesteps most of the usual runtime costs**.

*Simple explanation:* In plain Python, `a + b` has to ask at runtime "what type is `a`? what type is `b`? how do I add them?" every single time. If you tell Cython "`a` and `b` are C `double`s", it can skip all those questions and emit one CPU addition.

### 3.2 Key properties
- The generated C can use **all the optimizations the C/C++ compiler knows**, without Cython having to re-implement them.
- **Automatic conversions** between Python types and C types, so you can switch between the two worlds without doing anything by hand.
- **Calling external C, C++ and Fortran libraries is a native operation**; calling back and forth between Python code, Cython code and library code is trivial.

### 3.3 Why extending Python is better than "just writing C"
- If you must annotate every variable, attribute and return type, you might as well write C directly. But:
  > "**Anything that Cython can't determine statically is compiled with the usual Python semantics**, meaning that you can **selectively speed up only those parts** of your program that expose significant execution times."

### 3.4 The Pareto principle (80/20 rule)
- **80% of the runtime is spent in 20% of the source code.** So "a little bit of annotation in the right spot can go a long way."

### 3.5 The Cython workflow
1. **Develop in Python.**
2. If a significant amount of time goes to **Python overheads**, compile some or all of the project with Cython, perhaps adding **annotations to the critical parts**.
3. For code that spends nearly all its time **inside libraries** (FFTs, matrix multiplication, linear solvers), Cython plays the same **rapid-development** role as Python.
4. As you add new algorithms, write them **directly in Cython** and add a little type information to get "all the speed of C without all the headaches."

---

## 4. Page 3: A Simple Example: Integrating the Gamma Function

### 4.1 Making a C function available (`cdef extern`)
```cython
cdef extern from "gsl/gsl_sf.h":
    double gsl_sf_gamma(double x)
    double GSL_SF_GAMMA_XMAX
```
- `cdef extern from "header.h":` declares C functions and variables from a header file so Cython can call them. (Here: the Gamma function from the **GNU Scientific Library (GSL)**.)

### 4.2 The Cython function
```cython
def integrate_gamma(double a, double b, int n=10000):
    if (min(a, b) <= 0 or
        max(a, b) >= GSL_SF_GAMMA_XMAX):
        raise ValueError('Limits out of range (0, %f)' % GSL_SF_GAMMA_XMAX)
    cdef int i
    cdef double dx = (b - a) / n, result = 0
    for i in range(n):
        result += gsl_sf_gamma(a + i * dx) * dx
    return result
```

**What is Cython-specific:**
- `double a, double b, int n=10000` in the argument list: **C types for arguments**.
- `cdef int i` and `cdef double dx ..., result = 0`: **`cdef` declares C variables**.
- Everything else is plain Python (the `if`, the `raise`, the `for ... in range(...)`).
- "In effect, Cython provides a **mixture of C and Python programming**."

### 4.3 Performance claims
- **30× faster** than the equivalent **Python loop**.
- **Much more memory efficient (but not faster)** than the NumPy version:
```python
import numpy as np
y = scipy.special.gamma(np.linspace(a, b, n, endpoint=False))
y *= ((b - a) / n)
result = np.sum(y)
```
(The NumPy version builds an array of `n` values, while the loop needs only a single running total.)

> "Cython especially shines in more complicated examples where **for loops are the most natural or only viable solution**."

---

## 5. Pages 3-4: Writing Fast High-Level Code

**Theme:** The Cython compiler has **tailored, optimized translations of common Python idioms**, so you can write simple, readable Python and still get efficient C. Only look closer at code that still proves slow in benchmarks.

### 5.1 The `for` loop
- Python's `for` is really a **for-each** over any iterable (for example lines of a file).
- There is no special syntax for an integer loop; the idiom is `for i in range(1000):`.
- Cython **recognizes this pattern** and turns it into **an efficient C `for` loop**, when the **value range and loop-variable type allow it**.

### 5.2 `enumerate`
```python
for line_no, line in enumerate(f):
    print("%d: %s" % (line_no, line))
```
- Cython reduces `enumerate` to a **simple counter variable** and loops over the iterable itself, with **no extra overhead**.

### 5.3 Loops over low-level data
- Cython's `for` has optimizations for the **built-in Python containers and strings**, and can iterate directly over **C arrays of known size** and **sliced pointers**:
```cython
cdef char* c_string = get_pointer_to_chars(10)
cdef char char_val
for char_val in c_string[3:10]:             # chars at offsets 3..9
    print(char_val in b'abcABC')
```

### 5.4 Cascaded `if` → `switch`
```python
if int_value == 1:
    func_A()
elif int_value in (2, 3, 7):
    func_B()
else:
    func_C()
```
- C compilers often make **`switch`** statements faster than sequential `if-else`. If Cython knows `int_value` is a **C integer type (for example an enum)**, it **extracts an equivalent `switch` statement**.

### 5.5 Compiled classes
- Python classes are very dynamic (methods and attributes can be added, inspected and changed at runtime), which costs performance.
- Cython can **compile classes into C-level struct layouts with virtual function tables**, integrated seamlessly into the Python class hierarchy "without any of the Python overhead."
- Useful for **trees, graphs, maps and other heterogeneous, hierarchical data** that does not fit into arrays.

---

## 6. Pages 4-6: Typical Use Cases

Cython has been used "from the **half a million lines of Cython code in Sage**, to providing Python-friendly wrappers to C libraries, to small personal projects."

### 6.1 Sparse matrices
- SciPy provides the high-level sparse operations, but **constructing** a sparse matrix often follows **complicated rules for which entries are non-zero**.
- This is rarely expressible with NumPy expressions. The naive way needs **temporary arrays the size of the dense matrix**, which **defeats the purpose** of sparse storage.
- In Cython you fill arrays **element by element**, then build the SciPy matrix:

```cython
import numpy as np
cimport numpy as np
...
cdef np.ndarray[np.intc_t] rows, cols
cdef np.ndarray[double] values
rows   = np.zeros(nnz, dtype=np.intc)
cols   = np.zeros(nnz, dtype=np.intc)
values = np.zeros(nnz, dtype=np.double)
cdef int idx = 0
for idx in range(0, nnz):
    # compute next non-zero matrix element
    ...
    rows[idx] = row; cols[idx] = col
    values[idx] = value
return scipy.sparse.coo_matrix((values, (rows, cols)), shape=(N, N))
```
- `cimport numpy` gives Cython compile-time knowledge about NumPy arrays; `np.ndarray[double]` declares a typed buffer for **fast element access**.
- This is the same COO (coordinate) format you saw in the SciPy 1.0 notes.

### 6.2 Data transformation and reduction

**The expression:** `v = np.sqrt(x**2 + y**2 + z**2)` for three large arrays.
- In most cases **pure NumPy is enough**: "already optimized and usually fast enough."
- **Exceptions (where Cython helps):**

| Case | Problem with NumPy | Why Cython helps |
|---|---|---|
| **Very small** data, evaluated **many times** | Python overhead of the NumPy expression dominates | A loop in Cython removes that overhead |
| **Very large** data | **Large temporary arrays** and temporary results **repeatedly moved over the memory bus**; "the memory bus can easily become the main bottleneck, not the CPU" (Alted, 2010) | A loop uses **no temporary buffers** |

- NumPy would square `x` into a temporary, square `y` into another, add them into a third, and so on.
- **Cython version:**
```cython
cimport libc
...
cdef np.ndarray[double] x, y, z, v
x = ...; y = ...; z = ...
v = np.zeros_like(x)
for i in range(x.shape[0]):
    v[i] = libc.sqrt(x[i]**2 + y[i]**2 + z[i]**2)
```
- Speedup: **about a factor of ten for large arrays**.
- If you do many such transformations, also look at **numexpr** and **Theano**. Theano can **reformulate the expression for optimal numerical stability** and run it on a **highly parallel GPU**.

*(This is the same "temporaries and memory traffic" idea that TorchInductor attacks with fusion in the PyTorch 2 paper.)*

### 6.3 Optimization and equation solving
- Solvers need a **callback** function that evaluates your function. The algorithm takes each step based on previous values, so the process is **inherently sequential**.
- **Medium to large problems:** standard scientific Python routines work with Cython. **Declare types inside the callback** and pass it to the solver like any Python function. Typing variables plus the **reduced call overhead of Cython-implemented functions** can give a noticeable gain.
  - **Rough indicator:** a **40× speedup** on a particular **ordinary differential equation in 12 variables**.
- **Small problems (few variables):** evaluating the function is so quick that the **Python function-call overhead per step** matters. Options: call **existing C or Fortran code** directly from Cython (for example, **Sage** has Cython wrappers around the **GSL ODE solvers**), or implement the algorithm directly in Cython so there is **no callback at all** (for example Newton's method for a single-variable equation).

### 6.4 Non-rectangular arrays and data repacking

**Context (cosmology):** Satellite experiments such as the **Wilkinson Microwave Anisotropy Probe (WMAP)** produce high-resolution images of the **Cosmic Microwave Background**. The images are **spherical** (a value for every direction on the sky).

- The **spherical harmonic transform** ("a Fourier transform on the sphere") of these maps gives **complex coefficients `a_lm`** with indices `0 ≤ l ≤ l_max` and `−l ≤ m ≤ l`.
- Storage: `a_00` (the map average), then three elements for the dipole `a_1,−1, a_1,0, a_1,1`, and so on. This fits in a **1D array** with element `(l, m)` at position **`l² + l + m`**.
- **Problem:** NumPy functions like `np.var` expect **rectangular** arrays. If the data were rectangular you could write `np.var(data, axis=1)` to get the variance per `l`, averaging over `m`. With this triangular layout that does not work. Workarounds (`reduceat`, masked arrays) exist, but "it is much more straightforward to **write the obvious loops over `l` and `m` using Cython**."
- **Comparisons (`l_max = 1500`):**

| Approach | Speed relative to Cython |
|---|---|
| Python + NumPy: loop over `l`, call `np.var` on sub-slices | **27× slower** |
| Python: naive double loop over `l` and `m` | **More than 1000× slower** |

- (The variance per `l`, the **power spectrum**, is the primary quantity of interest to observational cosmologists.)
- The transform itself is done by the Fortran library **HEALPix**, called from Cython using **Fwrap**. But HEALPix outputs a **2D array with roughly half of the elements unoccupied**: wasteful and inconvenient. With **1D arrays** each set of coefficients can be treated as a vector for **linear algebra and covariance estimation**. A Cython loop **repacks the data quickly**.
- **Moral:** "With all the existing code out there wanting data in slightly different order and formats, **for loops are not about to disappear**."

---

## 7. Pages 6-8: Fwrap (Fortran Wrappers)

### 7.1 What it is
- C and C++ integrate directly with Cython. **Fortran** wrappers are generated with **Fwrap**, a **separate utility distributed separately** from Cython.
- Fwrap **automates wrapping Fortran source in C, Cython and Python**.
- It supports most of **Fortran 90/95/2003** features and nearly all **Fortran 77** source. **Not supported at the time: derived types and function callbacks** (planned for an upcoming release).
- It relies on the **C interoperability features of Fortran 2003** (supported by recent compilers), so the wrappers are **portable across platforms and compilers**.
- It handles Fortran **parsing and generation automatically** and generates a **build script** that builds a Python extension module portably.

### 7.2 Comparison with F2PY and others
- Similar tools: **F2PY** (ships with NumPy, capable for Fortran 77), **PyFort**, **Forthon**.
- Fwrap's difference: it **uses Cython to create the Python bindings**.
  - **Manual tuning is easy**: edit the generated Cython code instead of using a restricted domain-specific language.
  - **Less overhead** when calling Fortran from Cython.

### 7.3 Worked example: LAPACK's `DGESDD` (singular value decomposition)
Computes `A = U · diag(S) · VT`. The Fortran 90 interface (with `INTENT` attributes added and work arrays removed for clarity):

```fortran
SUBROUTINE DGESDD(JOBZ, M, N, A, LDA, S, U, LDU, VT, LDVT, INFO)
  CHARACTER, INTENT(IN) :: JOBZ
  INTEGER, INTENT(OUT) :: INFO
  INTEGER, INTENT(IN)  :: LDA, LDU, LDVT, M, N
  DOUBLE PRECISION, INTENT(INOUT) :: A(LDA, *)
  DOUBLE PRECISION, INTENT(OUT)   :: S(*), U(LDU, *), VT(LDVT, *)
END SUBROUTINE DGESDD
```
(`INTENT(IN)` = input only, `INTENT(OUT)` = output, `INTENT(INOUT)` = both.)

**Using the wrapped routine from Python:**
```python
>>> import numpy as np
>>> from numpy.random import rand
>>> m = 10
>>> rand_array = rand(m, m)
>>> a = np.asfortranarray(rand_array, dtype=np.double)   # column-major layout
>>> s  = np.empty(m,      dtype=np.double, order='F')
>>> u  = np.empty((m, m), dtype=np.double, order='F')
>>> vt = np.empty((m, m), dtype=np.double, order='F')
>>> from fw_dgesdd import dgesdd
>>> jobz = 'A'                                           # compute all output vectors
>>> (a, s, u, vt, info) = dgesdd(jobz, m, n, a, m, s, u, m, vt, m)
```
(The paper's snippet uses `n` without defining it; with all dimensions equal to `m`, `n = m`.)

**Key points:**
- **`np.asfortranarray` / `order='F'`** ensure **column-major (Fortran) order**, so **no copying** is needed when passing arrays to Fortran (compare the C vs Fortran order discussion in the NumPy 2011 notes).
- `INTENT(OUT)` **array** arguments must be passed in; the subroutine **fills them in place** (no copies for numeric types). Scalar `INTENT(OUT)` arguments like `INFO` need not be passed.
- The return value is a **tuple of all arguments declared `out`, `inout` or with no intent**. The `a` array appears in both the arguments and the return tuple, but **no copy is made**.
- **Verification:**
```python
>>> s_diag = np.diag(s)
>>> a_computed = np.dot(u, np.dot(s_diag, vt))
>>> np.allclose(a, a_computed)
True
```
- Calling the routine from Cython is **identical**, and the arguments can be typed to reduce call overhead.
- Fwrap handles **assumed-size** (like the example), **assumed-shape** and **explicit-shape** arrays, and has options to **hide redundant arguments** like `LDA`, `LDU`, `LDVT`.
- Resources: fwrap.sourceforge.net and the fwrap-users mailing list.

---

## 8. Page 8: Limitations

### 8.1 Compared with pure Python

| Limitation | Details and mitigations from the paper |
|---|---|
| **Compilation time and a separate build phase** | Most projects mix **Python and Cython** (the Python parts need no recompiling). Cython can still compile **some Python modules** for speed |
| **Experimental "pure" mode** | **Decorators** declare static types; they are **valid Python and ignored by the interpreter**, but used by Cython when compiled. Gives a **fast edit-run cycle** plus high runtime performance |
| **Code distribution** | Many projects **ship the generated `.c` files** instead of requiring Cython. These compile **against Python 2.3 to 3.2 unmodified** in the distutils setup |

### 8.2 Compared with C and Fortran: parallelism
- **Limited shared-memory parallelism** because of the **Global Interpreter Lock (GIL)** (only one Python thread runs Python bytecode at a time).
- Cython lets you mark sections as containing **only C code (`nogil`)**, which can run in parallel, but this "can quickly become tedious."
- **No OpenMP support** at the time of writing.
- **Message-passing parallelism with multiple processes (for example MPI) is very well supported.**

### 8.3 Compared with C++: no templates
- No built-in **template** support (writing code that works efficiently with many data types).
- You either **repeat code for each data type** or use an **external templating system**, "in the same way that is often done for Fortran codes."

### 8.4 When is it worth it? (judgment calls from the paper)
Ask:
- **Purpose:** a single experiment (compile time may exceed Python's run time) or a **core library function** where speed matters?
- Is the bulk of time spent in **low-level number crunching in your code**, or in **calls to external libraries**?
- **How easy is it to express the computation as NumPy operations?**
- **Sequential algorithms** (equation solving, statistical simulations) **cannot avoid a loop**. How badly pure-Python loops hurt depends on the case.

---

## 9. Page 8-9: Further Reading

- The **Cython Tutorial** (Behnel, Bradshaw, Seljebotn; SciPy 2009 proceedings).
- *Fast numerical computations with Cython* (Seljebotn, SciPy 2009): optimization strategies and benchmarks.
- docs.cython.org (most up to date) and the cython-users mailing list.
- Other references: Alted (CiSE 2010, why modern CPUs are starving: the memory-bus bottleneck), Wilbers et al. (comparison of tools for speeding up numerical Python), Pyrex, Sage, Theano, numexpr.

---

## 10. Modern Update (What Changed Since 2010)

These points are **not from the paper**. They are from my own knowledge, so check the current Cython docs for details.

| In the paper (2010) | Today |
|---|---|
| `np.ndarray[double] x` (buffer syntax with `cimport numpy`) | **Typed memoryviews**, for example `double[:] x` or `double[:, ::1] A`, are the recommended way to access array data fast, with no `cimport numpy` required |
| "No OpenMP support" | `cython.parallel.prange` provides **OpenMP-based parallel loops** (with the GIL released) |
| "No templates; repeat code per type" | **Fused types** let one function work for several C types |
| Experimental "pure" mode with decorators | **Pure Python mode** is much more mature, including type annotations (`x: cython.double`) |
| Python 2.3 to 3.2 | Modern Cython supports Python 3 (Cython 3.x); Python 2 is gone |
| Build with distutils | Use `cythonize()` in `setup.py` or `pyproject.toml`, `pyximport` for quick tests, or `%%cython` in Jupyter notebooks |
| Hard to know what is slow | `cython -a file.pyx` produces an **annotated HTML** report; yellow lines have Python overhead |
| Safety checks cost time | Compiler directives such as `boundscheck(False)` and `wraparound(False)` can remove index checks once code is tested |
| Fwrap for Fortran | Still useful in principle; for many Fortran libraries people now also use **F2PY** (now part of NumPy tooling) |

**Connections to your other notes:**
- **SciPy 1.0:** about 3% Cython, used as glue and for hot loops (`cKDTree` was fully Cythonized, big speedup in Fig. 3), plus the **Cython BLAS/LAPACK wrappers** (`scipy.linalg.cython_blas`).
- **scikit-learn:** Cython is one of its three underlying technologies for speed and for binding compiled libraries.
- **PyTorch 2:** it attacks the same overhead and memory-traffic problems with an automatic compiler instead of hand annotation.

---

## 11. Quick Revision Sheet

### 11.1 Cython syntax cheat sheet (from the paper)

| Syntax | Meaning |
|---|---|
| `cdef int i` | Declare a **C variable** |
| `cdef double dx = ..., result = 0` | Declare and initialize several C variables |
| `def f(double a, int n=10)` | A **Python-callable function** with **typed arguments** |
| `cdef extern from "header.h":` | **Declare external C** functions and variables |
| `cimport numpy as np` | Import **compile-time** declarations for NumPy |
| `cdef np.ndarray[double] x` | A **typed NumPy buffer** (fast element access) |
| `nogil` | Mark a section as **pure C**, able to run without the GIL |
| `for i in range(n)` with typed `i` | Compiled to a **C `for` loop** |
| `if/elif` on C ints/enums | Compiled to a **C `switch`** |
| `cdef class` | A **compiled class** (C struct + vtable), part of the Python hierarchy |

### 11.2 Key terms

| Term | Meaning |
|---|---|
| **Cython** | Python extended with C types, compiled to C |
| **Python/C API** | The C interface to Python's internals (hard to learn) |
| **Extension module** | A compiled module (`.so` / `.pyd`) that Python can import |
| **Static typing** | Declaring types at compile time, avoiding runtime type lookups |
| **Pareto principle** | 80% of runtime is in 20% of the code |
| **Memory bus bottleneck** | Moving data between memory and CPU, not computing, limits speed |
| **Temporary array** | Intermediate array created by a compound NumPy expression |
| **Callback** | A function you pass to a solver to be called repeatedly |
| **GIL** | Global Interpreter Lock: one thread runs Python at a time |
| **Fwrap** | Tool that wraps Fortran in C, Cython and Python |
| **F2PY** | NumPy's Fortran-to-Python wrapper tool |
| **Fortran order (column-major)** | Columns stored contiguously (vs C order, row-major) |
| **INTENT(IN/OUT/INOUT)** | Fortran argument direction markers |
| **Pyrex** | The project Cython was forked from |
| **Pure mode** | Cython types given with Python-valid decorators |

### 11.2b Key numbers

| Fact | Value |
|---|---|
| Gamma integral vs Python loop | **30× faster** |
| `sqrt(x²+y²+z²)` loop vs NumPy (large arrays) | **about 10× faster** |
| ODE callback typed in Cython (12 variables) | **40× speedup** |
| Spherical-harmonic variance, `np.var` per `l` loop (`l_max = 1500`) | Python/NumPy **27× slower** than Cython |
| Spherical-harmonic variance, naive Python double loop | **more than 1000× slower** |
| Sage | **about 500,000 lines** of Cython |
| SciPy in 2010 | 200k lines C++, 60k C, 75k Fortran, about 70k Python |
| Index for `a_lm` in a 1D array | `l² + l + m` |

### 11.3 When to use what (the paper's guidance)

| Situation | Best tool |
|---|---|
| Computation is a clean whole-array expression, moderate size | **NumPy** |
| Many whole-array expressions, memory-bound, or GPU wanted | **numexpr / Theano** |
| Inherently sequential loop, or complicated element-by-element rules | **Cython** |
| Very small arrays called many times | **Cython loop** (removes NumPy call overhead) |
| Very large arrays where temporaries hurt | **Cython loop** (no temporaries) |
| Calling existing C/C++ libraries | **Cython** (or SWIG, ctypes, Boost.Python) |
| Calling Fortran libraries | **Fwrap** (or F2PY) |
| Non-rectangular or irregular data | **Cython loops** |

### 11.4 Five big ideas of the paper
1. **Start in Python, annotate only the hot spots** (the 80/20 rule): Cython compiles unannotated code with normal Python semantics.
2. **Static C types remove Python's runtime overhead**, so loops run at C speed (examples: 30×, 10×, 40×, 27×, 1000×).
3. **Cython recognizes Python idioms** (`range`, `enumerate`, `if/elif`) and turns them into **efficient C**, so you can keep readable code.
4. **Cython is the bridge to C, C++ and Fortran** (Fwrap for Fortran), lowering the barrier between "users" and "developers".
5. **Know the limits:** build step, GIL and parallelism, no templates, and use NumPy when it is enough.

---

## 12. Self-Test Questions

1. What two problems does Cython address?
2. Why does the paper say rewriting existing C and Fortran code in Python would be "a waste"? What numbers about SciPy illustrate this?
3. How are Cython and Pyrex related, and how do they differ?
4. Compare SWIG, ctypes and Cython in terms of redeclaration and compile stage. What risk does ctypes have?
5. What does `cdef extern from` do?
6. In `integrate_gamma`, which parts are Cython-specific and which are normal Python?
7. How does `integrate_gamma` compare with the Python loop and with the NumPy version?
8. What is the Pareto principle and how does it shape the Cython workflow?
9. Give three Python idioms that Cython optimizes and what each becomes.
10. What is special about Cython's compiled classes?
11. Why is building a sparse matrix element by element hard in NumPy, and how does Cython help?
12. When is NumPy enough for `np.sqrt(x**2 + y**2 + z**2)`, and when does Cython help? Why?
13. What alternatives does the paper suggest for many array transformations, and what can Theano do?
14. Why do ODE and equation-solving callbacks benefit from Cython typing? What speedup was reported?
15. For small problems with few variables, what two options avoid callback overhead?
16. Explain the spherical harmonic example: how is `a_lm` stored in 1D, and why does `np.var(data, axis=1)` not work?
17. What speed comparisons were given for the power-spectrum calculation?
18. What is Fwrap, and how does it differ from F2PY?
19. Why does the Fwrap example call `np.asfortranarray` or use `order='F'`?
20. What does the `dgesdd` return tuple contain, and are the arrays copied?
21. List the limitations of Cython given in the paper.
22. What is the GIL, and what does `nogil` allow?
23. How does the paper suggest working around the lack of templates?
24. What factors should you consider when deciding whether to use Cython?

<details>
<summary>Answers</summary>

1. Python's large overhead for numerical loops, and the difficulty of efficiently using existing C and Fortran code.
2. Because the code is large, well tested and valuable; Python's role is to couple existing components. SciPy had over 200,000 lines of C++, 60,000 lines of C and 75,000 lines of Fortran versus about 70,000 lines of Python.
3. Cython is a friendly fork of Pyrex. Pyrex aims for a smooth blend of Python and C; Cython preserves Python semantics where possible and adds numerical features (fast NumPy array access). The syntaxes are diverging (for example C++ calling).
4. SWIG can auto-wrap C/C++ (no redeclaration) but needs compilation; Cython and ctypes need redeclaration; SWIG and Cython need a compile stage and ctypes does not. With ctypes, a wrong declaration can cause unpredictable crashes without warning.
5. It declares C functions and variables from a header file so Cython code can call them.
6. Cython-specific: typed arguments (`double a`, `int n`) and `cdef` declarations. The rest (the `if`, `raise`, `for ... in range`) is normal Python.
7. About 30× faster than the Python loop, and much more memory efficient than the NumPy version (but not faster).
8. 80% of runtime is spent in 20% of the code, so you write Python first and annotate only the performance-critical parts.
9. `for i in range(n)` becomes a C `for` loop; `enumerate` becomes a simple counter; cascaded `if/elif` on C integers becomes a `switch`. (Also loops over C arrays and sliced pointers.)
10. They compile to C struct layouts with virtual function tables, integrate with the Python class hierarchy, and avoid Python's dynamic overhead; useful for trees, graphs and other heterogeneous data.
11. The nonzero pattern follows complicated rules not expressible as NumPy expressions, and the naive method needs temporaries the size of the dense matrix. Cython loops fill the row, column and value arrays element by element, then a COO matrix is built.
12. NumPy is enough for most cases. Cython helps for very small data evaluated many times (removes Python overhead) and very large data (avoids large temporaries and repeated memory-bus traffic); the speedup is about 10× for large arrays.
13. numexpr and Theano; Theano can reformulate expressions for numerical stability and compute on a GPU.
14. The callback is called very often, so typing variables and the reduced call overhead of Cython functions help; a 40× speedup was seen on an ODE with 12 variables.
15. Call existing C or Fortran code directly from Cython (for example Sage's GSL ODE wrappers), or implement the algorithm directly in Cython (for example Newton's method for a single variable) so no callback is needed.
16. Coefficients are stored in a 1D array with `(l, m)` at index `l² + l + m`. The data is not rectangular (each `l` has `2l+1` values), so `np.var(data, axis=1)` does not apply.
17. Looping over `l` and calling `np.var` on slices was 27× slower than Cython; a naive Python double loop over `l` and `m` was more than 1000× slower (with `l_max = 1500`).
18. A tool that automatically wraps Fortran in C, Cython and Python. It uses Cython for the Python bindings, so manual tuning is done in generated Cython code and calls from Cython have less overhead; F2PY uses its own restricted domain-specific language and mainly targets Fortran 77.
19. To lay the array out in column-major (Fortran) order so no copy is needed when passing it to Fortran.
20. All arguments declared `out`, `inout` or with no intent (a, s, u, vt, info). No copies are made for numeric arrays.
21. Compilation time and a separate build phase; distribution of generated C; limited shared-memory parallelism because of the GIL (no OpenMP then); no built-in templates; experience needed to decide when to use it.
22. The Global Interpreter Lock, which limits Python's multithreading. `nogil` marks sections containing only C code that can run in parallel.
23. Repeat code for each data type or use an external templating engine (many Python template engines can generate Cython code).
24. The purpose of the code (one-off experiment vs core library function), where time is spent (own number crunching vs external libraries), how easily the computation can be expressed in NumPy, and whether the algorithm is inherently sequential.

</details>

---

## 13. Hands-On Practice (Modern Cython)

> The syntax below is from recent Cython versions (typed memoryviews and pure Python mode), which are *not* in the 2010 paper. Check the Cython docs if something differs for your version.

### 13.1 A first Cython module: `fast.pyx`
```cython
# fast.pyx
# cython: boundscheck=False, wraparound=False
import numpy as np
from libc.math cimport sqrt, exp

# --- like the paper's integrate_gamma, but integrating exp(-x^2) with no GSL needed ---
cdef double f(double x):
    return exp(-x * x)

def integrate_f(double a, double b, int n=10000):
    cdef int i
    cdef double dx = (b - a) / n, result = 0
    for i in range(n):
        result += f(a + i * dx) * dx
    return result

# --- like the paper's sqrt(x^2 + y^2 + z^2) loop, with typed memoryviews ---
def norm3(double[:] x, double[:] y, double[:] z):
    cdef Py_ssize_t i, n = x.shape[0]
    out = np.empty(n)
    cdef double[:] v = out
    for i in range(n):
        v[i] = sqrt(x[i] * x[i] + y[i] * y[i] + z[i] * z[i])   # no temporaries
    return out
```

### 13.2 Build it: `setup.py`
```python
from setuptools import setup
from Cython.Build import cythonize

setup(ext_modules=cythonize("fast.pyx", annotate=True))   # annotate=True also writes fast.html
```
```bash
pip install cython
python setup.py build_ext --inplace
```
Open `fast.html`: **yellow lines still have Python overhead**; white lines are pure C.

### 13.3 Time it against Python and NumPy
```python
import math, time
import numpy as np
import fast

# 1. Integration: pure Python loop vs Cython
def integrate_py(a, b, n=1_000_000):
    dx = (b - a) / n
    return sum(math.exp(-(a + i * dx) ** 2) * dx for i in range(n))

for name, fn in [("python", integrate_py), ("cython", fast.integrate_f)]:
    t0 = time.perf_counter(); r = fn(0.0, 5.0, 1_000_000); print(name, r, time.perf_counter() - t0)

# 2. Large-array expression: NumPy vs Cython loop
n = 20_000_000
x, y, z = (np.random.rand(n) for _ in range(3))
t0 = time.perf_counter(); v1 = np.sqrt(x**2 + y**2 + z**2); print("numpy ", time.perf_counter() - t0)
t0 = time.perf_counter(); v2 = fast.norm3(x, y, z);          print("cython", time.perf_counter() - t0)
print(np.allclose(v1, v2))
# The paper reports about 10x for large arrays; your number depends on your CPU and NumPy version.
```

### 13.4 Quick experiments in Jupyter
```python
%load_ext Cython
```
```cython
%%cython -a
def count(int n):
    cdef int i, s = 0
    for i in range(n):
        s += i % 7
    return s
```

### 13.5 Pure Python mode (the paper's "experimental" idea, now mature)
```python
# purepy.py  (valid Python; Cython uses the annotations when compiled)
import cython

def integrate(a: cython.double, b: cython.double, n: cython.int = 10000) -> cython.double:
    i: cython.int
    dx: cython.double = (b - a) / n
    result: cython.double = 0.0
    for i in range(n):
        result += (a + i * dx) ** 2 * dx
    return result
# Run it as plain Python, or compile it: cythonize -i purepy.py
```

### 13.6 The paper's irregular-data example in plain Python (to compare with a Cython loop later)
```python
import numpy as np

lmax = 1500
n = (lmax + 1) ** 2
data = np.random.randn(n)                        # a_lm stored 1D at index l*l + l + m

def idx(l, m):
    return l * l + l + m

# variance per l (the "power spectrum"): slice for each l, covering m = -l .. l
power = np.array([np.var(data[idx(l, -l): idx(l, l) + 1]) for l in range(lmax + 1)])
print(power[:5])
# Exercise: write the same with explicit loops over l and m in a .pyx file and
# compare timings (the paper reports 27x for np.var-per-l and >1000x for pure Python double loops).
```

**Suggested exercises:**
1. Build `fast.pyx`, open the annotated HTML, then remove the type declarations and see which lines turn yellow.
2. Change `norm3` to use the older `np.ndarray[double]` buffer syntax with `cimport numpy` and compare speed.
3. Add `from cython.parallel import prange` and parallelize the loop in `norm3` (you need OpenMP compiler flags in `setup.py`).
4. Re-write one of your slow loops from your Python or DSA practice (for example a nested-loop DP) in Cython and measure the gain.
5. Time `fast.integrate_f` with and without `boundscheck(False)` to see the cost of safety checks.

---

## 14. Reading Order for Your Papers

| Order | Paper | You learn |
|---|---|---|
| 1 | NumPy array (2011) | How arrays work in memory |
| 2 | **Cython (2011)** | **How to make loops fast and call C/Fortran** |
| 3 | Array programming with NumPy (2020) | NumPy's role and the ecosystem |
| 4 | SciPy 1.0 (2020) | The algorithm layer (uses Cython heavily) |
| 5 | pandas (2010) | Labelled tables and time series |
| 6 | scikit-learn (2011) | Classical machine learning |
| 7 | Jupyter (2016) | Interactive, reproducible notebooks |
| 8 | Attention Is All You Need (2017) | The Transformer |
| 9 | PyTorch 2 (2024) | Compiling models for speed |

*Tip:* Read Cython right after the 2011 NumPy array paper (same special issue). Together they explain why NumPy's memory model and Cython's typed loops work so well together.

---

*Notes prepared from "Cython: The Best of Both Worlds" (Behnel, Bradshaw, Citro, Dalcin, Seljebotn, Smith; IEEE Computing in Science and Engineering, 2011). Section 10 (modern update) and Section 13 (practice code) are my own additions for orientation and are not claims from the paper. The paper's `integrate_gamma` example uses GSL; the practice code uses `libc.math` so it needs no extra library.*
