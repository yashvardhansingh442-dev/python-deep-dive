# The NumPy Array: A Structure for Efficient Numerical Computation: Detailed Notes

**Authors:** Stéfan van der Walt (Stellenbosch University, South Africa), S. Chris Colbert (Enthought, USA), Gaël Varoquaux (INRIA Saclay, France)
**Published in:** *Computing in Science and Engineering* (IEEE), 2011, Vol 13(2), pp. 22-30
**DOI:** 10.1109/MCSE.2011.37
**HAL ID:** inria-00564007 (author preprint, submitted 7 Feb 2011)
**Companion paper:** *Array programming with NumPy* (Harris et al., Nature 2020). That one is the big-picture review. **This one is the technical "how it works under the hood" paper.**

---

## 0. One-Paragraph Summary

A NumPy array is really just **a convenient description of a block of memory**. Because the array is described by a *pointer + data type + shape + strides*, NumPy can look at the same memory in many different ways **without copying data** (slicing, transposing, reshaping, even reinterpreting bytes). The paper shows three techniques that make numerical code fast in a high-level language: **(1) vectorizing calculations, (2) avoiding copying data in memory, and (3) minimizing operation counts** (for example with broadcasting). It ends by showing how NumPy can share data with other code through **memory mapping**, the **array interface** and **structured data types**.

---

## 1. Page 2: Introduction and Basic Usage

### 1.1 The three performance techniques (from the abstract)
1. **Vectorizing calculations**: replace Python for-loops with whole-array operations.
2. **Avoiding copying data in memory**: use views, in-place operations, memory mapping and shared memory.
3. **Minimizing operation counts**: for example, broadcasting does fewer operations than building big grids.

**Paper structure:**
1. The NumPy array structure
2. How to use it for efficient computation
3. How to share array data with other libraries

### 1.2 Why Python's built-in structures are not enough
- Python has rich high-level structures: **lists** (collections of objects), **dictionaries** (hash tables) and so on.
- But they are **not ideally suited to high-performance numerical computation**.
- (A Python list stores pointers to separate Python objects. A NumPy array stores raw numbers packed together.)

### 1.3 History in one line
- In the **mid-1990s**, an international team of **volunteers** began building a data structure for efficient array computation. It evolved into the **N-dimensional NumPy array**.
- The NumPy package = the array **plus** a set of mathematical functions.
- Used in academia, national laboratories and industry, "from gaming to space exploration."

### 1.4 What is a NumPy array?
- A **multidimensional, uniform collection of elements**.
- Characterized by **(1) the type of its elements** and **(2) its shape**.
- Example: a matrix is an array of shape `(M × N)` holding floats or complex numbers.
- **Unlike matrices:**
  - Arrays can have **any number of dimensions**.
  - Elements can be other kinds, such as **booleans or dates** (even combinations).
- **Key sentence:** "Underneath the hood, a NumPy array is really just a convenient way of describing one or more blocks of computer memory, so that the numbers represented may be easily manipulated."

### 1.5 Basic usage conventions
```python
import numpy as np
```
Code is shown as it appears in an **IPython prompt**: `In [3]: np.__version__` gives `Out[3]: '1.4.1'` (the NumPy version at the time).

### 1.6 Indexing and slicing basics
- Use `[]` to index elements.
- Slicing format: **`start:stop:step`**
- Python uses **zero-based indexing**.

| Goal | Code |
|---|---|
| First two rows | `x[:2, :]` |
| Columns 1 through 3 | `x[:, 1:4]` |
| Every second row | `x[::2, :]` |

---

## 2. Pages 3-4: The Structure of a NumPy Array (a View on Memory)

### 2.1 The five attributes of an ndarray
(*ndarray* = N-dimensional array)

| Attribute | What it is | Example |
|---|---|---|
| **Data pointer** | Memory address of the first byte of the array | n/a |
| **Data type description (dtype)** | Kind of elements | float, integer |
| **Shape** | Size along each axis | `(10, 10)` is a 10×10 array; `(5, 5, 5)` is a 3D block (for example a mesh grid of x, y, z coordinates) |
| **Strides** | **Number of bytes to skip in memory to get to the next element** along each axis | For a `(10, 10)` array of bytes, strides are `(10, 1)`: 1 byte to the next column, 10 bytes to the next row |
| **Flags** | Whether the array may be modified, and whether the memory layout is **C-** or **Fortran-contiguous** | n/a |

**Footnote on memory order:**
- **C** is **row-major**: rows are stored one after another.
- **Fortran** is **column-major**: columns are stored one after another.

> "NumPy's strided memory model deserves particular attention, as it provides a powerful way of viewing the same memory in different ways without copying data."

### 2.2 Worked example 1: strides of a 3×3 array

```python
x = np.arange(9).reshape((3, 3))
# array([[0, 1, 2],
#        [3, 4, 5],
#        [6, 7, 8]])

x.strides        # (24, 8)
```

**Why (24, 8)?**
- On a 64-bit system, the default integer is **64 bits = 8 bytes**.
- Next **column** means skip **1** integer = **8 bytes**.
- Next **row** means skip **3** integers = 3 × 8 = **24 bytes**.

### 2.3 Worked example 2: a view using slicing

```python
y = x[::2, ::2]
# array([[0, 2],
#        [6, 8]])

y.strides        # (48, 16)
```

- `y` takes **every second element** along each axis.
- Strides **double** from (24, 8) to (48, 16). It simply jumps farther each step.
- **x and y share the same memory.** `y` is a **view** on `x`.

```python
y[0, 0] = 100
x
# array([[100,   1,   2],
#        [  3,   4,   5],
#        [  6,   7,   8]])      <- x changed too!
```

### 2.4 Worked example 3: transpose (zero cost)

```python
xT = x.T
# array([[100,   3,   6],
#        [  1,   4,   7],
#        [  2,   5,   8]])

xT.strides       # (8, 24)    <- strides just swapped!
```

- Transposing does **not move any data**. NumPy just **swaps the strides**.

### 2.5 Worked example 4: reshape (zero cost)

```python
z = x.reshape((1, 9))
# array([[100, 1, 2, 3, 4, 5, 6, 7, 8]])

z.strides        # (72, 8)
```

- Next element: 8 bytes.
- "Next row" of 9 elements: 9 × 8 = **72 bytes**.

### 2.6 Worked example 5: reinterpret the bytes (change dtype)

```python
z.dtype = np.dtype('uint8')     # view the same memory as raw bytes
z.shape                          # (1, 72)
z.strides                        # (72, 1)
```

- The same 72 bytes are now seen as **72 one-byte numbers**.
- The first value is `100` (the low byte of the 64-bit integer 100) followed by zeros.
- Modern note: assigning to `.dtype` still works in many versions but is discouraged. The safer way is `z.view(np.uint8)`.

### 2.7 The big lesson of this section
- "In each of these cases, the resulting array points to the **same memory**. The difference lies in the way the data is **interpreted**, based on **shape, strides and data-type**."
- **No data is copied**, so these operations are **extremely efficient**.
- You can even set **strides, shape and dtype manually**, as long as they are all compatible.

**Summary table of the examples:**

| Operation | Shape | Strides | Data copied? |
|---|---|---|---|
| `x` (original) | (3, 3) | (24, 8) | n/a |
| `x[::2, ::2]` | (2, 2) | (48, 16) | No (view) |
| `x.T` | (3, 3) | (8, 24) | No (view) |
| `x.reshape((1, 9))` | (1, 9) | (72, 8) | No (view) |
| `z` as `uint8` | (1, 72) | (72, 1) | No (view) |

---

## 3. Pages 4-5: Vectorization

### 3.1 The problem with loops
- In any scripting language, **careless for-loops** are slow, especially when a simple operation is applied to every element of a large data set.
- **Vectorization** = grouping those element-wise operations together so NumPy runs them in **fast C code**.

### 3.2 Example: multiply a vector by 3

**Loop / list comprehension way:**
```python
a = [1, 3, 5]
b = [3*x for x in a]        # [3, 9, 15]
```

**Vectorized way:**
```python
a = np.array([1, 3, 5])
b = 3 * a                   # array([ 3,  9, 15])
```

- "Vectorized operations in NumPy are implemented in **C**, resulting in a significant speed improvement."
- Works for **scalar-array** and **array-array** operations:
```python
b - a                       # array([ 2,  6, 10])   (element-wise subtraction)
```

### 3.3 Introducing broadcasting
When two arrays have **different shapes but share a common dimension**, the operation is **broadcast**, meaning NumPy "expands" the arrays so the operation becomes valid.

```python
m = np.arange(6).reshape((2, 3))
# array([[0, 1, 2],
#        [3, 4, 5]])

b + m        # b = [3, 9, 15]
# array([[ 3, 10, 17],
#        [ 6, 13, 20]])
```

- `b` (length 3) is added to **each row** of `m`.
- **Memory saving:** the broadcasted arrays are **never physically built**. NumPy just uses the right elements while computing.
- **Footnote:** under the hood this works using **strides of zero**. A stride of 0 means "do not move in memory," so the same element is reused again and again.

### 3.4 Broadcasting rules (important)

**Rule:** Two dimensions are compatible when they are **equal**, or when **either is 1** (or `None`). When one is 1, it is stretched to the larger size. Dimensions are matched **starting from the right** (trailing dimensions).

**Example from the paper:** `x` has shape `(2, 4, 3)` and `y` has shape `(4, 1)`.

```
x   (2, 4, 3)
y   (   4, 1)
-------------
z   (2, 4, 3)
```

- Last dimension: 3 vs 1 → OK (1 stretches to 3).
- Middle: 4 vs 4 → OK (equal).
- First: 2 vs (missing) → OK (it is simply taken as 2).
- Result shape: `(2, 4, 3)`.

---

## 4. Pages 5-7: Vectorization and Broadcasting Examples

### 4.1 Example A: Evaluating a function on many numbers

```python
def f(x):
    return x**2 - 3*x + 4

x = np.arange(1e5)

y = [f(i) for i in x]     # for-loop: about 500 ms
y = f(x)                   # vectorized: about 1 ms
```

**Result: about 500x faster** (500 ms to 1 ms).

#### The hidden cost: temporary arrays
`f(x)` quietly becomes:
```python
a = x**2
b = 3*x
c = a - b
fx = c + 4
```
Each line makes a **new temporary array**. For very large `x`, this memory allocation slows things down.

#### The fix: in-place operations
```python
def g(x):
    fx = x**2          # allocate output once
    fx -= 3*x          # in-place: no new array for the result
    fx += 4            # in-place
    return fx
```
- `g(x)` takes **600 microseconds**, almost **twice as fast** as naive vectorization.
- We did **not** do `3*x` in place because **that would modify the original `x`**.
- **Lesson:** NumPy gives easy vectorization **without giving up control over memory allocation**.
- Even more speed: use **Cython, Theano or numexpr**, which reduce load on the **memory bus**. Cython is especially useful where code **cannot be vectorized easily**.

### 4.2 Example B: Finite differencing (derivatives with slicing)

**Idea:** Approximate a derivative as `Δy / Δx` using slices.

```python
x = np.arange(0, 10, 2)        # array([0, 2, 4, 6, 8])
y = x**2                        # array([ 0,  4, 16, 36, 64])

dy_dx = (y[1:] - y[:-1]) / (x[1:] - x[:-1])
# array([ 2,  6, 10, 14, 18])           forward divided difference
```

**How it works:**
- `y[1:]` = from index 1 to the end.
- `y[:-1]` = from index 0 to one before the end.
- `y[1:] - y[:-1]` = each element minus the one **before** it.
- Dividing by the same difference on `x` gives the **forward divided difference**.

**Central difference:** just change the slices.
```python
dy_dx_c = (y[2:] - y[:-2]) / (x[2:] - x[:-2])
# array([ 4,  8, 12, 16])
```

- For 1000 elements, NumPy is about **100x faster** than a pure Python for-loop.
- (True derivative of x² is 2x, so at x = 2, 4, 6, 8 the central differences 4, 8, 12, 16 match exactly.)

### 4.3 Example C: Creating a 3D grid with broadcasting

**Goal:** Build a 3D array of distances

**R(i, j, k) = √(i² + j² + k²)**, for i, j, k each from **−100 to 99** (200 values each).

#### Naive vectorized way (uses `mgrid`)
```python
i, j, k = np.mgrid[-100:100, -100:100, -100:100]
# each of i, j, k has shape (200, 200, 200)
R = np.sqrt(i**2 + j**2 + k**2)
```

**Cost:**
- 4 named arrays (i, j, k, R) + **5 temporary arrays**, each about **64 MB** (200³ × 8 bytes).
- Total memory about **576 MB**.
- About **48 million operations**.

(The paper also notes that in C, a nested for-loop needs no temporary arrays at all, but it is much more code.)

#### Broadcasting way (uses `ogrid` or reshaped 1D vectors)
```python
i = np.arange(-100, 100).reshape(200, 1, 1)    # "row" vector   (depth axis 0)
j = np.reshape(i, (1, 200, 1))                  # "column" vector
k = np.reshape(i, (1, 1, 200))                  # "depth" vector

# shorthand:
i, j, k = np.ogrid[-100:100, -100:100, -100:100]

R = np.sqrt(i**2 + j**2 + k**2)                 # shape (200, 200, 200)
```

- `i`, `j`, `k` are **tiny 1D vectors** (200 numbers each, about 1.6 KB) but oriented along **different axes**.
- NumPy **broadcasts** them into the full 3D result.

**Cost comparison (from the paper):**

| | `mgrid` (naive) | `ogrid` (broadcasting) |
|---|---|---|
| Total memory | about 576 MB | about 128 MB |
| Operations | about 48 million | about 16 million |
| Time | 410 ms | 182 ms |
| Speed-up | n/a | about **2x** plus much less memory |

**Where do the savings come from?** The squares are computed on 200-element vectors (only 200 operations each), not on 200³ arrays. Only the additions and the final square root touch the full 3D array.

(Fig. 1 in the paper shows this visually: left, three full cubes x, y, z; right, only thin slices for x, y, z, all combined into the full r cube.)

### 4.4 Example D: Computer vision (3D points to 2D pixels)

**Setup:**
```python
points = np.random.random((100000, 3))    # n x 3: 100,000 3D points
camera = np.array([[500.,   0., 320.],
                   [  0., 500., 240.],
                   [  0.,   0.,   1.]])   # 3 x 3 camera matrix
```

**Goal:** project each 3D point to 2D pixel coordinates:
1. Multiply each point by the camera matrix (matrix dot product).
2. Divide the result by its **third component** (perspective division).

```python
vecs = camera.dot(points.T).T                      # matrix product
pixel_coords = vecs / vecs[:, 2, np.newaxis]       # divide by z with broadcasting
```

**Explanation:**
- `.dot` is the **matrix product** (different from `*`, which is element-wise). It uses fast **BLAS** libraries when available.
- `points.T` turns `(n, 3)` into `(3, n)`, so the `3×3` camera matrix can multiply it. The final `.T` turns the result back into `(n, 3)`.
- `vecs[:, 2]` is the third column, shape `(n,)`.
- `np.newaxis` makes it shape `(n, 1)` (a column vector) so **broadcasting** divides each row by its own third element.
- Time: **9 ms**, about **70x faster** than a Python for-loop.

### 4.5 A warning from the authors
> "Vectorization and broadcasting is **no panacea**."

When repeated operations act on **very large chunks of memory**, it can be better to use an **outer for-loop with a vectorized inner loop**, so the data fits in the **CPU cache**.

---

## 5. Pages 6-9: Sharing Data (Avoiding Copies with Other Code)

The theme continues: **performance often improves by preventing repeated copying of data**. This section shows how NumPy can use **foreign memory** (memory not allocated or controlled by NumPy) without copying.

### 5.1 Memory mapping (`np.memmap`)

**Idea:** An array stored on **disk** can be accessed directly **without loading it all into RAM**. Useful when you only need a small part of a very large array. A memory-mapped array has **the same interface as a normal NumPy array**.

**Step 1: create and fill a memory-mapped file**
```python
a = np.memmap('/tmp/myarray.memmap', mode='write', shape=(300, 300), dtype=np.int)
a.flat = np.arange(300 * 300)     # treat it as 1D and fill
a.flush()                          # write data to disk
```

**Step 2: open it later and modify part of it**
```python
b = np.memmap('/tmp/myarray.memmap', mode='r+', shape=(300, 300), dtype=np.int)
b[100, :] *= 2                     # double row 100
b.flush()                          # save changes to disk
```

- `mode='write'` creates or overwrites the file. `mode='r+'` opens an existing file for read and write.
- **`flush()`** writes the changes back to the disk.
- Modern note: `dtype=np.int` was removed in newer NumPy versions. Use `dtype=int` or `dtype=np.int64`.

### 5.2 The array interface for foreign memory

**Problem:** Sometimes memory is created by **foreign code**, for example a result from a **C++ or Fortran library**. How can NumPy use it **without copying**?

**Solution:** NumPy defines the **array interface**. Any object that has a valid **`__array_interface__`** dictionary attribute can be viewed by NumPy as an array.

**Most important keys:**
| Key | Meaning |
|---|---|
| `data` | Address of the data in memory (plus a read-only flag) |
| `shape` | Shape of the array |
| `typestr` | Kind of elements stored |

#### The paper's example: `MutableString`
```python
import ctypes

class MutableString(object):
    def __init__(self, s):
        # allocate string memory with ctypes
        self._s = ctypes.create_string_buffer(s)

        self.__array_interface__ = {
            'shape': (len(s),),                             # 1D, length of string
            'data': (ctypes.addressof(self._s), False),     # address; False = not read-only
            'typestr': '|u1',                               # 1-byte unsigned ints
        }

    def __str__(self):
        return str(buffer(self._s))
```
- `ctypes` lets Python use C libraries directly. `create_string_buffer` allocates memory and `addressof` gets its position.
- In `'|u1'`: `|` means endianness is irrelevant, `u` means unsigned integer, `1` means 1 byte.

**Using it:**
```python
m = MutableString('abcde')
am = np.asarray(m)           # view the bytes as an array
# array([ 97,  98,  99, 100, 101], dtype=uint8)

am += 2                       # modify through NumPy
# array([ 99, 100, 101, 102, 103], dtype=uint8)

print m                       # cdefg   <- the original string changed!
```

- 'a' = 97, 'b' = 98, ... After adding 2: 99 ('c'), 100 ('d'), 101 ('e'), 102 ('f'), 103 ('g').
- The **same memory** is shared. Changing the array changes the string.
- **Lesson:** NumPy can interpret **any block of memory** if you describe it through the array interface.
- Modern note: the example is Python 2 (`print m`, `buffer`). In Python 3 you would use `print(m)` and `bytes(self._s)`.

### 5.3 Structured data types (compound elements)

**Background:** NumPy arrays are **homogeneous**: every element has the same dtype. But that one dtype can be **compound**, for example `(integer, float)`. Arrays of compound elements are called **structured arrays**.

**Example experiment** with two fields per measurement:
- **Timestamp** in nanoseconds (64-bit unsigned integer)
- **Position** (x and y coordinates as floats)

```python
dt = np.dtype([('time', np.uint64),
               ('pos', [('x', float),
                        ('y', float)])])

x = np.array([(1, (0,   0.5)),
              (2, (0,  10.3)),
              (3, (5.5, 1.1))],
             dtype=dt)
```

**Querying fields:**
```python
x['time']                        # array([1, 2, 3], dtype=uint64)

times = (x['time'] >= 2)         # [False, True, True]
x[times]['pos']['x']             # array([0. , 5.5])   x-coords where time >= 2
```

**Reading binary files in one line:**
- Suppose `foo.dat` stores records: first 8 bytes = uint64 timestamp, next 16 bytes = two float64 values (x, y).
- Doing this by hand means reading bytes, converting types and handling **endianness** for each field.
- With a structured dtype:
```python
data = np.fromfile("foo.dat", dtype=dt)
```
Done. One line.

---

## 6. Page 9: Conclusion (Authors' Own Summary)

1. The N-dimensional array is a **high-level data structure that makes vectorizing for-loops easy**.
2. Its **sophisticated memory description** allows many operations **without copying any data**, giving big gains as data sets grow.
3. **Broadcasting** combines arrays of different dimensions and **reduces the number of operations**.
4. When used well, **most computation time is spent in vectorized array operations**, not in slow Python for-loops.
5. Further speed-ups come from **optimizing compilers such as Cython**, which exploit **cache effects** better.
6. Result: numerical problems can be written as **high-level code**, which makes scientific code **transparent and easy to maintain**.

**Footer notes:**
- NumPy's documentation is maintained through a **Wikipedia-like community forum** (docs.scipy.org), with discussion on the project **mailing list**.
- **"NumPy is a volunteer effort."**

---

## 7. Quick Revision Sheet

### Key terms

| Term | One-line meaning |
|---|---|
| **ndarray** | NumPy's N-dimensional array |
| **Data pointer** | Memory address of the first byte |
| **dtype** | Type of each element |
| **Shape** | Number of elements along each axis |
| **Strides** | Bytes to skip to move one step along each axis |
| **Flags** | Writeable? C- or Fortran-contiguous? etc. |
| **C-contiguous (row-major)** | Rows stored one after another |
| **Fortran-contiguous (column-major)** | Columns stored one after another |
| **View** | A different interpretation of the *same* memory (no copy) |
| **Vectorization** | Running element-wise operations in fast C instead of Python loops |
| **Broadcasting** | Stretching arrays with size-1 (or missing) dimensions to match, without copying |
| **Temporary array** | Hidden intermediate array created during a compound expression |
| **In-place operation** | `+=`, `-=` and so on: write the result into existing memory |
| **memmap** | Array backed by a file on disk, accessed without loading all of it |
| **`__array_interface__`** | Dictionary describing foreign memory so NumPy can view it as an array |
| **Structured array** | Array whose elements are compound records with named fields |

### All the numbers in the paper

| Experiment | Loop / naive | NumPy | Gain |
|---|---|---|---|
| Evaluate `x**2 - 3x + 4`, 10⁵ points | about 500 ms | 1 ms (vectorized) | about 500x |
| Same function, in-place version `g` | 1 ms | 600 µs | about 2x over naive vectorization |
| Finite differences, 1000 elements | pure Python | NumPy | about 100x |
| 3D grid R, 200³ | 410 ms, about 576 MB (`mgrid`) | 182 ms, about 128 MB (`ogrid`) | about 2x, 4.5x less memory |
| Camera projection, 10⁵ points | Python loop | 9 ms | about 70x |

### Five big ideas of the paper
1. A NumPy array = **pointer + dtype + shape + strides (+ flags)**: a *description* of memory.
2. **Views** let you slice, transpose, reshape and reinterpret **with zero copying**.
3. **Vectorization** moves loops into C. **In-place operations** avoid hidden temporaries.
4. **Broadcasting** (stride 0 under the hood) cuts both memory and operation counts.
5. NumPy can share memory with the outside world through **memmap**, **`__array_interface__`** and **structured dtypes**.

---

## 8. Self-Test Questions

1. What are the five attributes that describe a NumPy array?
2. For `x = np.arange(9).reshape(3, 3)` with 8-byte integers, what are `x.strides`?
3. What are the strides of `x.T`, and why does transposing cost nothing?
4. Why does `y = x[::2, ::2]` double the strides?
5. If you change `y[0, 0]` in the example above, does `x` change? Why?
6. Which of the following shapes can broadcast together: `(2, 4, 3)` and `(4, 1)`; `(3,)` and `(4,)`?
7. What is a temporary array, and how can in-place operations avoid it?
8. Why did the authors not compute `3*x` in place in function `g`?
9. Why is the `ogrid` approach faster and smaller than `mgrid`?
10. In the camera example, what does `np.newaxis` do and why is it needed?
11. What is memory mapping, and when is it useful?
12. What three keys of `__array_interface__` are most important?
13. What is a structured array, and what does `np.fromfile(..., dtype=dt)` save you from doing?
14. Name one situation where the authors say vectorization is *not* the best choice.

<details>
<summary>Answers</summary>

1. Data pointer, data type (dtype), shape, strides, flags.
2. `(24, 8)`.
3. `(8, 24)`. NumPy just swaps the strides; no data moves.
4. It skips every second element along each axis, so each step jumps twice as far in memory.
5. Yes. `y` is a view sharing memory with `x`.
6. `(2, 4, 3)` and `(4, 1)` work (result `(2, 4, 3)`). `(3,)` and `(4,)` do not (3 vs 4, neither is 1).
7. A hidden intermediate array created in a compound expression like `x**2 - 3*x + 4`. In-place ops (`-=`, `+=`) write into an existing array instead of allocating new ones.
8. It would overwrite the original data in `x`.
9. `ogrid` builds three tiny 1D vectors and lets broadcasting form the 3D result, so squares are done on 200 elements instead of 8 million, and the big temporary arrays are avoided.
10. It turns `vecs[:, 2]` (shape `(n,)`) into shape `(n, 1)` so that dividing an `(n, 3)` array by it broadcasts correctly across each row.
11. Treating a file on disk as an array without loading it all into RAM. Useful for very large arrays when you need only part of them.
12. `data` (address), `shape`, and `typestr` (element type).
13. An array whose elements are compound records with named fields. `np.fromfile` avoids manually reading bytes field by field, converting types and handling endianness.
14. When repeated operations act on very large chunks of memory: an outer for-loop with a vectorized inner loop can use the CPU cache better.

</details>

---

## 9. Practice Code (Modern Python 3 / Current NumPy)

```python
import numpy as np

# 1. Strides and views
x = np.arange(9).reshape(3, 3)
print(x.strides)                  # (24, 8) on a 64-bit int system
y = x[::2, ::2]
print(y.strides)                  # (48, 16)
y[0, 0] = 100
print(x[0, 0])                    # 100 -> shared memory
print(np.shares_memory(x, y))     # True
print(x.T.strides)                # (8, 24)

# 2. Reinterpret bytes (safe way)
z = x.reshape(1, 9)
print(z.view(np.uint8).shape)     # (1, 72)

# 3. Vectorization vs loop
import time
def f(a): return a**2 - 3*a + 4
a = np.arange(1e5)
t = time.time(); [f(i) for i in a]; print("loop:", time.time() - t)
t = time.time(); f(a);              print("vectorized:", time.time() - t)

# 4. In-place version
def g(a):
    fx = a**2
    fx -= 3*a
    fx += 4
    return fx

# 5. Finite differences
xs = np.arange(0, 10, 2)
ys = xs**2
print((ys[1:] - ys[:-1]) / (xs[1:] - xs[:-1]))      # forward
print((ys[2:] - ys[:-2]) / (xs[2:] - xs[:-2]))      # central

# 6. Broadcasting grid with ogrid
i, j, k = np.ogrid[-100:100, -100:100, -100:100]
R = np.sqrt(i**2 + j**2 + k**2)
print(R.shape)                    # (200, 200, 200)

# 7. Camera projection
points = np.random.random((100000, 3))
camera = np.array([[500., 0., 320.],
                   [0., 500., 240.],
                   [0., 0., 1.]])
vecs = camera.dot(points.T).T
pixel_coords = vecs / vecs[:, 2, np.newaxis]

# 8. memmap
a = np.memmap('/tmp/myarray.memmap', mode='w+', shape=(300, 300), dtype=np.int64)
a[:] = np.arange(300 * 300).reshape(300, 300)
a.flush()
b = np.memmap('/tmp/myarray.memmap', mode='r+', shape=(300, 300), dtype=np.int64)
b[100, :] *= 2
b.flush()

# 9. Array interface (Python 3 version)
import ctypes
class MutableString:
    def __init__(self, s: bytes):
        self._s = ctypes.create_string_buffer(s)
        self.__array_interface__ = {
            'version': 3,
            'shape': (len(s),),
            'data': (ctypes.addressof(self._s), False),
            'typestr': '|u1',
        }
    def __str__(self):
        return self._s.value.decode()

m = MutableString(b'abcde')
am = np.asarray(m)
am += 2
print(m)                          # cdefg

# 10. Structured arrays
dt = np.dtype([('time', np.uint64), ('pos', [('x', float), ('y', float)])])
data = np.array([(1, (0, 0.5)), (2, (0, 10.3)), (3, (5.5, 1.1))], dtype=dt)
print(data['time'])
print(data[data['time'] >= 2]['pos']['x'])
```

---

## 10. How This Paper Connects to the Nature 2020 Paper

| This paper (2011) | Nature review (2020) |
|---|---|
| Deep dive on the **array structure** (strides, views, dtype) | Short summary of the same structure (Fig. 1a) |
| Examples of **vectorization and broadcasting** | Conceptual overview of vectorization, broadcasting, reductions |
| **Sharing data** via memmap and array interface | **Array protocols**, dispatch to Dask, CuPy, PyData/Sparse |
| NumPy as a fast container for **CPU in-memory data** | NumPy as the **interoperability layer** for CPU, GPU and distributed arrays |

**Reading order tip:** read the 2011 paper first for *how it works*, then the 2020 paper for *where it fits in the ecosystem*.

---

*Notes prepared from "The NumPy array: a structure for efficient numerical computation" (van der Walt, Colbert, Varoquaux, Computing in Science and Engineering, 13(2), 22-30, 2011), author preprint on HAL (inria-00564007). Code examples that were Python 2 or used removed NumPy aliases are updated in the practice section.*
