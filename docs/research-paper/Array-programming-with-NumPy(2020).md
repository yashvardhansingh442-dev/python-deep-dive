# Array Programming with NumPy: Detailed Notes

**Paper:** Array programming with NumPy
**Authors:** Charles R. Harris, K. Jarrod Millman, Stéfan J. van der Walt, Ralf Gommers, Travis E. Oliphant and others (26 authors)
**Published in:** *Nature*, Vol 585, 17 September 2020, pages 357-362
**DOI:** https://doi.org/10.1038/s41586-020-2649-2
**Type:** Review article (open access)

---

## 0. One-Paragraph Summary

NumPy is the main library for **array programming** in Python. Array programming means writing short, clear code that works on whole vectors, matrices and higher-dimensional arrays at once instead of one element at a time. A few core ideas (the array structure, indexing, vectorization, broadcasting and reductions) make this fast and easy. NumPy is the base of the whole scientific Python ecosystem (SciPy, pandas, Matplotlib, scikit-learn and others). It was used in the discovery of gravitational waves and in the first image of a black hole. Today NumPy also works as an **interoperability layer**: its API and "array protocols" let GPU arrays, distributed arrays and sparse arrays work with the same code.

---

## 1. Page 1: Abstract and History

### 1.1 What is array programming?
- A style of programming with a **compact and expressive syntax** for accessing, manipulating and operating on data in vectors, matrices and higher-dimensional arrays.
- Instead of writing loops, you write one expression that acts on the whole array.

### 1.2 Where NumPy is used
Physics, chemistry, astronomy, geoscience, biology, psychology, materials science, engineering, finance and economics.

**Famous examples (both in astronomy):**
1. Discovery of **gravitational waves**.
2. The **first imaging of a black hole** (Event Horizon Telescope).

### 1.3 Key claims in the abstract
- NumPy is the **foundation** of the scientific Python ecosystem.
- It is so widely used that other projects have built their own **NumPy-like interfaces and array objects**.
- NumPy is turning into an **interoperability layer** between different array libraries.
- Its API gives a flexible framework for the **next decade** of scientific and industrial analysis.

### 1.4 History: how NumPy was born

| Package | Time | What it did |
|---|---|---|
| **Numeric** | Mid-1990s | First array objects and array-aware functions in Python. Written in C, linked to fast linear algebra. Early use: steering C++ programs for **inertial confinement fusion** research at Lawrence Livermore National Laboratory. |
| **Numarray** | Early 2000s | A reimplementation of Numeric, made for big astronomical images from the **Hubble Space Telescope**. Added structured arrays, flexible indexing, memory mapping, byte-order variants, better memory use, IEEE 754 error handling and better type-casting rules. |
| **NumPy** | 2005 | A "best of both worlds" unification. It combined Numarray's features with Numeric's small-array speed and rich C API. |

**Why this matters:** Numeric and Numarray were similar but different enough that they **split the community**. NumPy ended that split.

### 1.5 NumPy today (as of the paper)
- "Now, 15 years later", NumPy underpins almost every Python library for scientific or numerical computing: **SciPy, Matplotlib, pandas, scikit-learn, scikit-image**.
- It is open-source and community-developed.
- It gives a **multidimensional array object** plus **array-aware functions**.
- The NumPy array is the **de facto exchange format** for array data in Python. Libraries pass data to each other as NumPy arrays.

### 1.6 The limit of NumPy
- NumPy works on **in-memory arrays using the CPU only**.
- New libraries for GPUs and other hardware have appeared. It is now very hard for them to split the community the way Numarray did, because so much work is built on NumPy.
- So NumPy is becoming a **central coordinating mechanism**. It defines a well-specified array API and **dispatches** it to specialized array implementations.

---

## 2. Page 2: NumPy Arrays (Core Concepts)

### 2.1 Anatomy of a NumPy array
A NumPy array is made of:
1. **A pointer to memory** (where the data lives).
2. **Metadata** that explains how to read that memory:
   - **Data type (dtype)**
   - **Shape**
   - **Strides**

(See Fig. 1a in the paper.)

### 2.2 Data type
- Describes what kind of elements the array holds.
- An array has **one single data type**.
- Every element takes the **same number of bytes**.
- Examples: real and complex numbers (lower and higher precision), strings, timestamps, pointers to Python objects.

### 2.3 Shape
- The number of elements **along each axis**.
- The number of axes is the **dimensionality**.
- Examples:
  - A vector of N numbers has shape `(N,)`.
  - A colour video is 4-dimensional with shape `(T, M, N, 3)`:
    - T = number of frames (time)
    - M, N = height and width in pixels
    - 3 = colour channels (red, green, blue)

### 2.4 Strides (the tricky one, explained simply)
**Problem:** Computer memory is a long straight line, but arrays can be 2D, 3D and so on. How do we map one to the other?

**Answer:** **Strides** tell NumPy *how many bytes to jump* in memory to move one step along each axis.

**Worked example from the paper:**
- A 2D array of floats with shape `(4, 3)`.
- Each element takes **8 bytes**.
- To go to the **next column**: jump 8 bytes.
- To go to the **next row**: jump 3 × 8 = **24 bytes**.
- So the strides are **`(24, 8)`**.

**Memory order:**
- NumPy can store arrays in **C order** (row by row) or **Fortran order** (column by column).
- This lets external libraries written in C or Fortran read NumPy data **directly**, with no copying.

### 2.5 How users interact with arrays
Three tools:
1. **Indexing**: access elements or subarrays.
2. **Operators**: `+`, `-`, `*` for element-wise (vectorized) operations, and `@` for matrix multiplication.
3. **Array-aware functions**: `sum`, `mean`, `max`, and so on.

Together they give an easy-to-read, high-level API while NumPy handles the fast low-level work.

### 2.6 Indexing (Fig. 1b and 1c)
Indexing can return:
- A single element
- A subarray
- Elements that satisfy a condition
- Elements selected by **other arrays**

**View vs copy (very important):**
- **Slicing** (for example `x[:, 1:]`, `x[:, ::2]`) returns a **view**. The data is **shared** with the original, which saves memory. Changing the view changes the original.
- **Indexing with masks, scalars or arrays** (for example `x[x > 9]`, `x[[0,1],[1,2]]`) returns a **copy**.

**Slice syntax:** `start:end:step`. Any part can be left blank.

**Examples from the paper**, with `x` being the 4×3 array `0..11`:

```python
x[1, 2]        # -> 5            (scalar index)
x[x > 9]       # -> [10, 11]     (boolean mask)
x[:, 1:]       # columns 1 and 2 (view, slice)
x[:, ::2]      # columns 0 and 2 (view, slice with step)
```

### 2.7 Vectorization (Fig. 1d)
- **Vectorization = operating on whole arrays instead of single elements.**
- It is the heart of array programming.
- Something that takes **tens of lines in C** can often be **one clear Python expression**.
- NumPy loops over elements in a near-optimal way. For example, it uses the strides to make the best use of the CPU's **fast cache memory**.

### 2.8 Broadcasting (Fig. 1e)
- Normally, you combine two arrays of the **same shape**.
- **Broadcasting** lets arrays with **different shapes** work together in an intuitive way.
- Simple example: adding a scalar to an array.
- More complex examples:
  - Scaling each column of an array.
  - Generating a grid of coordinates.
- Internally, one or both arrays are **virtually duplicated, without copying data in memory**, so the shapes match.
- Broadcasting is also used when you **index an array using arrays of indices** (Fig. 1c).

### 2.9 Reductions (Fig. 1f)
- Functions like `sum`, `mean`, `maximum` **aggregate** values along one, several or all axes.
- Rule: summing an **n-dimensional** array over **d axes** gives an array of dimension **n − d**.
- Example (4×3 array):
  - `sum(axis=0)` gives one value per column: `[18, 22, 26]`
  - `sum(axis=1)` gives one value per row: `[3, 12, 21, 30]`
  - `sum(axis=(0, 1))` gives a single number: `66`

### 2.10 Other things NumPy offers
- Creating, reshaping, concatenating and padding arrays
- Searching, sorting and counting data
- Reading and writing files
- Pseudorandom number generation and many probability distributions
- Fast **linear algebra** using backends like **OpenBLAS** or **Intel MKL**, optimized for the CPU in use

### 2.11 The paper's own example code (Fig. 1g)

```python
import numpy as np

x = np.arange(12)           # [0, 1, 2, ..., 11]
x = x.reshape(4, 3)         # 4 rows, 3 columns
# array([[ 0,  1,  2],
#        [ 3,  4,  5],
#        [ 6,  7,  8],
#        [ 9, 10, 11]])

np.mean(x, axis=0)          # array([4.5, 5.5, 6.5])  <- mean of each column

x = x - np.mean(x, axis=0)  # subtract column mean from every row (broadcasting)
# array([[-4.5, -4.5, -4.5],
#        [-1.5, -1.5, -1.5],
#        [ 1.5,  1.5,  1.5],
#        [ 4.5,  4.5,  4.5]])
```

**What happened:** This is **mean-centering** each column. It uses reshape, a reduction (`mean`) and broadcasting (subtracting a length-3 vector from a 4×3 array), all without a single loop.

### 2.12 Page 2 takeaway
A simple in-memory array, a syntax close to mathematics, and many array-aware functions together form "a productive and powerfully expressive array programming language."

---

## 3. Page 3: The Scientific Python Ecosystem

### 3.1 Why Python for science?
- Python is an open-source, general-purpose, interpreted language.
- It is good for ordinary tasks: cleaning data, using web resources, parsing text.
- Adding fast array operations and linear algebra lets scientists do **all their work in one language**.
- It is **famously easy to learn and teach**. Many universities use it as their first language.

### 3.2 NumPy and the Python language
- NumPy is **not in the Python standard library**, but has a good relationship with Python's developers.
- Python added **new syntax** (for example the `@` matrix multiplication operator) to make array code shorter and cleaner.
- Because it is outside the standard library, NumPy can set **its own release policies and development patterns**.

### 3.3 The foundation trio
- **NumPy**: arrays.
- **SciPy**: fundamental algorithms (mathematical, scientific and engineering routines).
- **Matplotlib**: publication-ready figures and visualizations.
- Plus an interactive environment: **IPython** or **Jupyter**.

Together, these give "a solid foundation for array programming in Python."

### 3.4 The layered ecosystem (Fig. 2)
The paper describes it as a tree growing from NumPy:

| Layer | Examples |
|---|---|
| **Foundation** | NumPy, SciPy, Matplotlib, IPython/Jupyter |
| **Technique-specific** | scikit-learn (machine learning), scikit-image (image processing), pandas and statsmodels (statistics), NetworkX (network analysis) |
| **Domain-specific** | Astropy (astronomy), Biopython (biology), NLTK (linguistics), QuantEcon (economics), cantera (chemistry), simpeg (geophysics) |
| **Application-specific** | eht-imaging, SunPy, QuTiP, librosa, PsychoPy, MDAnalysis, and many more |

NumPy also provides: **documentation standards**, **array testing infrastructure**, and **build support for Fortran and other compilers**.

### 3.5 Case study: the black hole image (eht-imaging)
The **Event Horizon Telescope (EHT)** collaboration built the **eht-imaging** library for radio interferometry imaging, analysis and simulation. Here is how each tool helped:

| Tool | Role |
|---|---|
| **NumPy** | Stores and manipulates numerical data at **every step**: raw data, calibration, image reconstruction |
| **SciPy** | General image-processing tools (filtering, image alignment); `scipy.optimize` for mathematical optimization |
| **scikit-image** | Higher-level image functions such as edge filters and Hough transforms |
| **NetworkX** | Verifies image-comparison consistency |
| **Astropy** | Handles astronomical file formats and time-coordinate transformations |
| **Matplotlib** | Visualizes the data and produces the **final image of the black hole** |

### 3.6 Interactive work and good engineering
- IPython/Jupyter is ideal for **exploratory data analysis**: inspect, manipulate and visualize data and iterate fast.
- Good statements are later stitched into **programs** or **notebooks** (code plus narrative).
- Bigger scientific work is done in a text editor or an **IDE** such as **Spyder**.
- NumPy also has a **culture of software-engineering best practices** (continued on page 4).

---

## 4. Page 4: Culture, and Array Proliferation and Interoperability

### 4.1 NumPy's engineering culture
- Early adoption of **distributed version control** (Git) and **code review**.
- **Continuous testing**: an extensive battery of automated tests runs for **every proposed change**.
- **Comprehensive, high-quality documentation**, integrated with the source code.
- The culture is **taught to newcomers**, not just practiced by leaders.
- The wider ecosystem adopted it too.

**Quote from the Royal Astronomical Society about Astropy (paraphrased):** The project gave hundreds of junior scientists experience in professional software practices (version control, unit testing, code review, issue tracking). These are vital skills often missing from formal physics and astronomy education.

### 4.2 Growth through data science and AI
- The rapid rise of **data science, machine learning and AI** boosted the scientific use of Python dramatically.
- NumPy and its ecosystem are taught in universities, boot camps and summer schools worldwide.
- Conclusion: "NumPy and its API have become truly ubiquitous."

### 4.3 What NumPy provides (and its design limits)
NumPy gives:
- **In-memory**, **multidimensional**, **homogeneously typed** arrays (single pointer and strided)
- **On CPUs only**
- It runs from **embedded devices to the world's largest supercomputers**
- Performance **approaching compiled languages**

For most of its life, this handled almost all array use cases.

### 4.4 The new problems
1. **Data too big for one machine.** Datasets now often exceed a single machine's memory and may live on many machines or in the cloud.
2. **New hardware for deep learning and AI:** GPUs, TPUs, FPGAs.

NumPy's **in-memory data model** cannot directly use this storage and hardware. Yet both distributed data and parallel hardware **fit the array programming paradigm well**. That creates a **gap** between modern hardware and the tools to use it.

### 4.5 The result: a proliferation of array libraries

| Library | What it does |
|---|---|
| **PyTorch, TensorFlow, Apache MXNet, JAX** | Their own array types. Run on CPU and GPU, in a distributed way, with **lazy evaluation** for extra optimization |
| **SciPy sparse, PyData/Sparse** | **Sparse arrays**: mostly zeros, store only the non-zero values |
| **Dask** | **Distributed arrays**, built on NumPy arrays as containers |
| **xarray** | **Labelled arrays**: refer to dimensions by name, not index. Example: `x[:, 1]` versus `x.loc[:, 'time']` |

### 4.6 Why new libraries copy the NumPy API
- It lowers the learning barrier for newcomers.
- It gives the community a **stable array interface**.
- It prevents schisms like Numeric vs Numarray.

**But there are downsides:**
- Experiments can fail. Theano and Caffe have **ceased development**.
- Each time you try a new library you must **change your imports** and check it supports every NumPy function you use.

### 4.7 The solution: array protocols (Fig. 3)
**Ideal goal:** Write code **once** and run it on NumPy arrays, GPU arrays, distributed arrays and so on, as needed.

**How:** NumPy provides **protocols** (contracts of operation). When you call a NumPy function on a foreign array, NumPy **dispatches** the call to the library that owns that array.

**Facts from the paper:**
- Over **400** of the most popular NumPy functions are supported.
- Implemented by **Dask, CuPy, xarray, PyData/Sparse** and others.
- Protocols **compose**. For example, **CuPy arrays inside Dask arrays** give distributed multi-GPU computing with minimal code change. This can scale to **millions of cores**.
- Protocols are a key feature and are expected to grow in importance.

**Fig. 3 example, same code, different array type:**

```python
import numpy as np
import dask.array as da

x = da.arange(12)            # a Dask array, not a NumPy array
x = np.reshape(x, (4, 3))    # NumPy function -> dispatches to Dask
np.mean(x, axis=0)           # returns a Dask array, shape=(3,)
x = x - np.mean(x, axis=0)   # same code as Fig. 1g
```

**Key insight:** The code is almost the same as the plain NumPy example, but the result is a lazy, distributed Dask array.

---

## 5. Page 5: Discussion

### 5.1 What NumPy combines
**The expressive power of array programming + the performance of C + the readability and versatility of Python**, in a mature, well-tested, well-documented, community-developed library.

### 5.2 When you need extreme speed
- Most important algorithms already have fast implementations in the ecosystem.
- For extreme optimization use **Cython, Numba or Pythran**. They extend Python and accelerate bottlenecks transparently.
- NumPy's **simple memory model** makes it easy to write hand-optimized **C or Fortran** that reads NumPy arrays and returns them to Python.
- With array protocols, you can also use specialized hardware with minimal code changes.

### 5.3 Origins and motivation
- NumPy was started by **students, faculty and researchers**.
- They wanted a free, open-source array library **without license servers or software protection dongles**.
- There was a sense of building something **consequential for the benefit of many**.
- Early contributors often had to write code from scratch in **Fortran and C**, so they appreciated an interactive, high-level array library.
- Design influences: **Basis, Yorick, R, APL**, and commercial tools like **IDL and MATLAB**.

### 5.4 Maturity
- What started as "adding an array object to Python" became the foundation of a huge ecosystem.
- It is "no longer a small community project, but core scientific infrastructure."
- Governance and funding:
  - Has a **roadmap** and a **process for proposing large changes**.
  - **Formal governance structures**.
  - Fiscally sponsored by **NumFOCUS** (a non-profit).
  - First funded development came from the **Moore and Sloan Foundations**.
  - Award from the **Chan Zuckerberg Initiative** (Essentials of Open Source Software programme).
- **Caveat:** development still depends heavily on **graduate students and researchers working in their free time**.

### 5.5 NumPy's new role
NumPy is now "the standard API for tensor computation and a central coordinating mechanism between array types and technologies in Python."

### 5.6 Challenges for the next decade
1. **Hardware changes:** new devices, and specialized hardware evolving as returns from Moore's law diminish.
2. **More users:** a wider variety of data science practitioners.
3. **Bigger data:** instruments like **light-sheet microscopes** and the **Large Synoptic Survey Telescope (LSST)**.
4. **New languages and compilers:** **Rust, Julia, LLVM** will bring new concepts and data structures.
5. **People and money:** needs **sustained funding** (government, academia, industry) and **a new generation of graduate students and contributors**.

---

## 6. Pages 5-6: References Worth Knowing

The paper has 57 references. These are the ones the authors highlighted as key further reading (with short descriptions from the paper):

| Ref | Paper | Why it matters |
|---|---|---|
| 11 | Pérez, Granger, Hunter. *Python: an ecosystem for scientific computing.* CiSE 2011 | Why the scientific Python ecosystem is so productive |
| 12 | Virtanen et al. *SciPy 1.0.* Nature Methods 2020 | Introduces SciPy; more detailed NumPy/SciPy history |
| 17 | van der Walt, Colbert, Varoquaux. *The NumPy array: a structure for efficient numerical computation.* CiSE 2011 | Deep dive into the array structure |
| 30 | Millman & Pérez. *Developing open source scientific practice.* 2014 | Software-engineering practices of the NumPy/SciPy communities |

**Other notable references:**
- Refs 3-4: Original **Numerical Python** (Numeric)
- Ref 6: **numarray** paper
- Ref 13: **Matplotlib**
- Ref 14: **pandas**
- Ref 15: **scikit-learn**
- Refs 38-40: **PyTorch, TensorFlow, MXNet**
- Ref 41: **xarray**
- Refs 43-45: **Cython, Numba, Pythran**
- Ref 56: **Julia**
- Ref 57: **LLVM**

---

## 7. Quick Revision Sheet

### Key terms

| Term | Meaning in one line |
|---|---|
| **ndarray** | NumPy's N-dimensional array: memory pointer + dtype + shape + strides |
| **dtype** | The single data type of all elements |
| **shape** | Size along each axis |
| **strides** | Bytes to jump in memory to move one step along each axis |
| **View** | Subarray that shares memory with the original (slices) |
| **Copy** | New independent array (masks, array indexing) |
| **Vectorization** | Whole-array operations instead of Python loops |
| **Broadcasting** | Automatic virtual stretching of shapes so they match, without copying |
| **Reduction** | Aggregating over axes (`sum`, `mean`, `max`), n axes minus d axes leaves n − d |
| **Array protocols** | Contracts letting NumPy functions dispatch to other array libraries |
| **Dispatch** | NumPy hands the call to the library that owns the array |
| **Lazy evaluation** | Delay computing until the result is needed, allowing optimization |
| **Sparse array** | Stores only the non-zero values |

### Key numbers and facts to remember
- **1990s:** Numeric appeared. **2005:** NumPy unified Numeric and Numarray.
- Strides example: shape `(4, 3)`, 8-byte floats gives strides `(24, 8)`.
- Reduction rule: n-D summed over d axes gives **n − d** dimensions.
- **400+** NumPy functions support the array protocols.
- Fiscal sponsor: **NumFOCUS**. Funders: **Moore, Sloan, Chan Zuckerberg**.

### Five big ideas of the paper
1. A NumPy array is **just memory + metadata** (dtype, shape, strides).
2. **Vectorization, broadcasting and reductions** replace loops with clear, fast, one-line code.
3. NumPy is the **base layer** of the scientific Python ecosystem.
4. The **array protocols** let one API drive CPU, GPU, distributed and sparse arrays.
5. NumPy is now **core infrastructure** that needs sustained funding and new contributors.

---

## 8. Self-Test Questions

1. What three pieces of metadata come with every NumPy array's data pointer?
2. For a `(5, 4)` array of 8-byte floats in C order, what are the strides?
3. Which kind of indexing returns a **view**, and which returns a **copy**?
4. Why does broadcasting not waste memory?
5. If you sum a 3D array over 2 axes, how many dimensions remain?
6. What split in the community did NumPy end in 2005?
7. Why can't plain NumPy use GPUs directly?
8. How do array protocols let `np.mean(dask_array)` work?
9. Name three tools for speeding up bottlenecks beyond NumPy.
10. What are two challenges the authors predict for the next decade?

<details>
<summary>Answers</summary>

1. Data type (dtype), shape and strides.
2. `(32, 8)`. A row has 4 elements × 8 bytes = 32 bytes.
3. Slicing returns a view. Masks, scalar and array indexing return copies.
4. The arrays are only *virtually* duplicated; no data is copied.
5. 3 − 2 = 1 dimension.
6. The Numeric vs Numarray divide.
7. NumPy has an in-memory, CPU-only data model.
8. NumPy dispatches the call to Dask through the protocols and returns a Dask array.
9. Cython, Numba, Pythran (or hand-written C/Fortran).
10. For example: evolving hardware, growing data scale, new languages and compilers, and the need for funding and new contributors.

</details>

---

## 9. Practice Code to Try Yourself

```python
import numpy as np

# 1. Inspect metadata
x = np.arange(12).reshape(4, 3)
print(x.dtype, x.shape, x.strides)   # int64 (4, 3) (24, 8)

# 2. View vs copy
v = x[:, 1:]          # view
v[0, 0] = 99
print(x[0, 1])        # 99 -> original changed

c = x[x > 9]          # copy
c[0] = -1
print(x.max())        # unchanged by c

# 3. Broadcasting
col_scale = np.array([1, 10, 100])
print(x * col_scale)  # scales each column

# 4. Reductions
print(x.sum(axis=0), x.sum(axis=1), x.sum())

# 5. Mean-centering (Fig. 1g)
x = np.arange(12).reshape(4, 3).astype(float)
x = x - x.mean(axis=0)
print(x)
```

---

*Notes prepared from the paper "Array programming with NumPy" (Harris et al., Nature 585, 357-362, 2020), licensed under CC BY 4.0.*
