# Numba: A LLVM-based Python JIT Compiler: Detailed Notes

**Authors:** Siu Kwan Lam, Antoine Pitrou, Stanley Seibert (all Continuum Analytics, Austin, Texas, USA)
**Published in:** *LLVM-HPC2015* workshop, Austin, TX, 15-20 November 2015 (ACM)
**ISBN / DOI:** 978-1-4503-4005-2/15/11 / 10.1145/2833157.2833162
**Subject area:** D.3.4 Programming Languages: Processors, Compilers, Optimization
**Keywords:** LLVM, Python, Compiler
**Funding:** DARPA XDATA program
**Companion paper:** *The NumPy array: a structure for efficient numerical computation* (van der Walt, Colbert, Varoquaux, 2011), which is reference [3]. **That paper explains *what* an ndarray is. This paper explains *how a compiler can exploit it* to remove Python's interpreter overhead.**

---

## 0. One-Paragraph Summary

Numba is a **function-at-a-time Just-in-Time (JIT) compiler for CPython** that turns a **subset of Python** (mainly **loops over NumPy ndarrays and numeric scalars**) into **efficient machine code through LLVM**. The user opts in by putting a **`@jit` decorator** on a function. On the first call with a new combination of argument types, Numba **inspects the argument types, runs local type inference, lowers the function to LLVM IR, and emits native code**. The result runs at speeds **comparable to C** (up to about **460x faster than CPython** on naive matrix multiplication). Numba also has **GPU back-ends (NVIDIA CUDA and AMD HSA)** that share most of the CPU compiler logic. The second half of the paper is an **experience report on using LLVM**: unstable APIs, inconsistent error handling, no ABI abstraction, awkward cross-module linkage in MCJIT, and a callback-style object-cache API that was a poor fit.

---

## 1. Page 1: Abstract and Introduction

### 1.1 The problem
- **Dynamic, interpreted languages** like Python are attractive to **domain experts and scientists** who experiment with new ideas.
- But **interpreter performance** is often a barrier when **scaling to larger data sets**.
- This paper presents a JIT compiler that focuses on **scientific and array-oriented computing**.
- Starting from simple Python syntax, Numba **compiles a subset of the language** into machine code **comparable in performance to a traditional compiled language**.
- The authors also **share their experience building a JIT on LLVM**.

### 1.2 Why Python is popular (and slow)
- Python is **dynamically typed** and **interpreted**.
- It is a "high productivity" language because of its **simple syntax, flexible semantics and large number of libraries**.
- This made it popular in **scientific computing**, which in turn created **demand for high-performance tools**.
- **NumPy** is one of the most important of these tools. It provides the **multi-dimensional array (`ndarray`)**, the foundation of efficient numeric computation in Python.

### 1.3 The ndarray, as relevant to Numba
- An ndarray is a **homogeneously typed data memory buffer**.
- Layout can be **C-contiguous, Fortran-contiguous, or arbitrarily strided** along each dimension.
- This allows **binding to HPC libraries written in C/Fortran** (**BLAS, LAPACK**).
- **Array expressions** (Python operators on ndarrays) trigger **element-wise operations implemented in C**. This is a large speed-up over interpreted Python.
- **But** writing the loop *yourself* in Python is slow because of **"multiple layers of indirection inside interpreted code."**

### 1.4 Why Numba was created
- Numba was **initially developed to optimize the inefficient use-cases of NumPy**, such as element-by-element loops.
- Indirection for ndarray indexing in the interpreter is **replaced by direct loads and stores from pointers**.
- **Before Numba**, users had two options for custom fast computation:
  1. Write a **Python C extension**.
  2. Use a hybrid language like **Cython** [4].
- Both are **error-prone** (manual **reference counting** of Python objects) and need **lots of boilerplate** even for simple cases.
- **Numba's promise:** annotate a compute-intensive Python function and compile it **without rewriting it in a low-level language**.

---

## 2. Pages 1-2: A JIT for Numeric Python

### 2.1 What kind of JIT is Numba?
| Property | Numba |
|---|---|
| Granularity | **Function-at-a-time** JIT |
| Target implementation | **CPython** (written in C, the most popular Python) |
| How it is delivered | A **library** loaded inside the CPython interpreter. It does **not replace the interpreter** |
| Initial focus | Python subset with heavy use of **ndarrays and numeric scalars in loops** |
| Tracing? | **No tracing** (unlike many JITs) |
| How code gets selected | **The user decorates** the functions to compile |

### 2.2 Why ndarrays make compilation easy
- The ndarray gives **dimensionality, type and data layout** information, so Numba can **generate specialized loops in machine code**.
- Native in-memory structure of an ndarray (this is exactly the NumPy paper's structure):
  - a **data pointer** to the base of the buffer
  - an integer array for **shape** (dimensionality)
  - an integer array for **strides** (bytes between elements along each dimension)
- Numba reads these fields **directly** to compute the **offset of an element from its index**.
- This **bypasses unnecessary indirection** and gives loops with performance **similar to compiled languages**.

### 2.3 Table 1: Numba vs C (the paper's only benchmark)
*Numba 0.20 and pure C, speed-up over CPython 3.4, for a **naive matrix multiplication**.*

| Matrix size | Numba | C |
|---|---|---|
| 64 x 64 | **463x** | 453x |
| 128 x 128 | **454x** | 407x |
| 256 x 256 | **280x** | 263x |
| 512 x 512 | **276x** | 268x |

**Observations:**
- Numba is **on par with, and here slightly ahead of, the C baseline** in every row.
- The gain **shrinks as the matrices grow** (463x to 276x). Larger data stresses memory and cache rather than raw instruction count.
- This is the evidence for the paper's claim "performance similar to equivalent code in a compiled language."

### 2.4 Supported features (as of the paper)
- The supported subset of Python and the standard library is **expanding**.
- Numba can already generate efficient code for **generators** and **array expressions**.

### 2.5 How the decorator model works (no tracing)
- The decorator **replaces the original Python function** with a **special object**.
- That object **JIT-compiles the function when first called with a new type signature**.
- To spare users **explicit type annotation**, Numba **inspects the argument types** and performs **local type inference**.
- Result: accurate type info for **every value in the function**, **without tracing execution**.

### 2.6 Semantic differences from CPython (important trade-offs)
Numba **violates some Python semantics** in ways that are "generally acceptable for high-performance numeric use cases."

| Python behavior | Numba behavior |
|---|---|
| **Big integers** (arbitrary size) | **Not supported.** Only **fixed-width integers up to 64 bits**, with **C-like semantics** |
| **Polymorphic types at runtime** | **Not supported.** The compiler must **resolve all polymorphism at compile time** (when the function is called) |
| Assigning a value of a different type to a variable | **Implicit coercion** occurs |

- The authors argue these rarely hurt because **ndarrays already have similar limitations**.
- The limitations **allow aggressive compiler optimization**.
- Future plan: **remove limitations when practical**, but **leave an option for the user to permit violating Python semantics** for optimization.

### 2.7 Multi-hardware support (a "novel feature")
- **NVIDIA CUDA** back-end via the **NVVM** library.
- **AMD HSA** back-end on **APUs** via **HLC**.
- NVVM and HLC are **vendor-specific versions of LLVM** with extra hardware support.
- **Design choice:** Numba does **not** try to create a **portable execution model** for all targets. It **directly exposes each GPGPU architecture's execution model** to Python.
- This lets users **tailor code to each architecture's features and performance** and gives access to **platform-specific operations** such as **thread barriers and atomic operations**.

---

## 3. Page 2: Other JIT Compilers for Python

| Project | What it was | Status / fate (per the paper) | Key point |
|---|---|---|---|
| **Psyco** | Opt-in compiler layered on CPython (closest to Numba) | **Discontinued** by author **Armin Rigo** | Had its **own x86-only code generator**. Architecture made **maintenance and evolution difficult** [7] |
| **Unladen Swallow** | **Google**-sponsored evolution of CPython with an **LLVM-based JIT** | **Discontinued** before significant results [8] | Aimed to support the **full range of existing Python code** and add "proven" optimizations progressively |
| **PyPy** | Alternative implementation, **own compilation infrastructure from scratch** | Active | Intends to support **full Python** [9] |
| **Pyston** | Alternative implementation **using LLVM** (Dropbox) | Active at the time | Intends to support **full Python** |

### How Numba positions itself
- **Opportunistic:** targets a **narrow subset** of use-cases and extracts **extremely good performance** (C/Fortran-like, or better on GPU).
- **Opinionated:** it **prefers and promotes array-oriented programming** using **NumPy ndarrays**.
- **Multi-target by design:** both **CPU and GPU** code handled by **one common compiler framework**.
- Contrast: the others (PyPy, Pyston, Unladen Swallow) try to be **general** and support the whole language.

---

## 4. Pages 2-4: Implementation

### 4.0 The big picture: the compilation pipeline

```
Python function (@jit)
        |  (first call with new argument types)
        v
  Python bytecode
        |  4.2 disassemble: recover basic blocks, stack -> registers
        v
     Numba IR
        |  4.4 type inference (data-dependency graph, fixed point)
        v
  Typed Numba IR
        |  4.5 high-level optimizations (loop lifting, array expressions)
        v
   Lowering (4.6) -> LLVM IR
        |  LLVM optimizes + emits machine code
        v
   Native code  (+ a wrapper that boxes / unboxes Python objects)
```

### 4.0.1 Decorator behavior
- Numba relies on **user annotation**: the **`@jit`** decorator.
- It substitutes the function with an object that **triggers compilation when called**.
- On each call, **argument types are inspected**:
  - **new set of types** gives a **specialized compiled version**
  - **seen before** reuses the **previously compiled version**

```python
from numba import jit

@jit
def foo(a):
    return a + a
```

### 4.0.2 Two compilation modes

| | **nopython mode** | **object mode** |
|---|---|---|
| When | Type of **every value** in the IR can be inferred | Type inference **fails** for some value, so **all values become Python objects** |
| How it runs | Everything lowered to **efficient machine code**, no Python runtime | Uses the **Python C-API** and the Python runtime |
| GIL | Can run **without the global interpreter lock** and in **parallel threads** | Needs the GIL |
| Speed | Fast (compiled-language level) | Equivalent to **"unrolling the interpreter loop"**, which only removes **interpreter overhead** |
| Role | The goal | A **fallback** |

### 4.1 Bytecode (page 3)
- During normal CPython execution, the interpreter creates a **new frame** and executes the function's **bytecode**.
- Bytecode is an **instruction stream similar to x86 assembly**: variable-length instructions, **absolute or relative jumps**.
- **Complex instructions** do multiple tasks. Examples:
  - **`JUMP_IF_TRUE_OR_POP`**: jumps to the target if top-of-stack (TOS) is true, otherwise pops TOS.
  - **`FOR_ITER`**: asks the iterator at TOS for its next value. If exhausted, **pops the stack and jumps to the end of the loop**. Otherwise **pushes the next value** and falls into the loop body.
- Both change **control flow with optional stack effect**, so they **cannot be mapped directly to LLVM IR**. The bytecode needs **several analysis stages** first.

### 4.2 Disassembling the bytecode (page 3)
**Two goals:**
1. Recover **basic blocks**.
2. Convert the **stack machine into a register machine**.

**Step 1: recover control flow**
- **Scan for jump targets** (they **start** basic blocks). **Jump instructions end** basic blocks.
- Because of the multi-task instructions, **heuristics** are needed to rebuild blocks correctly.
- Consequence: the disassembler **must be tailored to each CPython version**, since versions change the instruction set and how syntax is encoded.

**Step 2: simulate the stack**
- Once instructions are grouped into blocks, **simulate stack operations** to give each value a **virtual register**.
- Each basic block is simulated **individually**.
- If the stack is **empty when a pop occurs**, a **phi node** is inserted. Its incoming values are connected later to the **lingering stack value** from predecessor blocks.

### 4.3 Internal representation: Numba IR (page 3)
- The bytecode is translated into the **Numba IR**, a **higher-level representation** than bytecode that captures **control flow as basic blocks** and **values in variables**.
- **Scoping to reduce the effect of mono-typing:** an assignment counts as a **new variable definition** when that definition is **visible to all subsequent basic blocks**. Otherwise it **stores into the previous definition**.

```python
@jit
def foo():
    a = 1
    bar(a)
    a = a + 2.5
    bar(a)
    a = a + 2j
    bar(a)
    return a
```
- This creates **three definitions of `a`**, typed **integer, float, complex**.
- So the **three calls to `bar` use three different overloads**.
- (Idea: it is a lightweight form of **SSA-style variable versioning**, which lets one Python name hold different types over time.)

### 4.4 Type inference (page 3)
- **Local type inference** on the Numba IR **at call time**, so argument types are known.
- Algorithm:
  1. Build a **data-dependency graph** to propagate types.
  2. **Each node is a function call.** Built-in operators like `+` are **implicit function calls**.
  3. Function signatures live in a **registry**. Given argument types, the inferencer **looks up the entry and gets the return type**.
  4. If a value gets **different return types**, the types are **unified by coercion**, preferring to **avoid information loss** (e.g. int and float unify to float).
  5. **Coercion is only for numeric types and certain built-ins.**
  6. The graph can have **cycles (loops)**, so inference **runs until a fixed point**.
  7. If inference **fails**, **all values get the generic "Python object" type** (object mode).

### 4.5 High-level optimizations (pages 3-4)
Done **after typing, before lowering**. They use **high-level knowledge of Python semantics**.

#### 4.5.1 Deferred loop specialization (loop lifting)
- Loops are probably **compute-intensive**.
- In a function compiled in **object mode**, Numba **extracts the loops into a new function**.
- The new function acts like a **`@jit` function and defers compilation until its call site**.
- This gives a **second chance** to compile the hot loop in **nopython mode**.
- **Detection is simple with CPython bytecode:** the **`SETUP_LOOP`** bytecode marks each loop's span. Numba **copies those bytecodes into a new function** and **replaces the loop with a call**.
- (Why it matters: one unsupported line no longer drags the whole function into slow object mode.)

#### 4.5.2 Array expressions
- Formed when **built-in operators** (`+`, `**`, ...) are applied to ndarrays.
- After type inference, a pass **finds array expressions and rewrites them into a loop**.
- **Benefit:** avoids **temporary arrays** for intermediate results.

```python
@jit
def axpy(a, x, y):
    return a * x + y
```

| | Normal Python/NumPy | Numba |
|---|---|---|
| Arrays allocated | **2** (one for `a*x`, one for the final sum) | **1** (output only) |
| Loops over data | 2 passes | **1 fused loop** |
| Intermediate values | Stored in memory | Held in **CPU registers** |

*(This directly attacks the "hidden temporary arrays" problem described in the NumPy 2011 paper, Section 4.1.)*

### 4.6 Lowering (page 4)
- "Straightforward": all values are typed, so each operation is translated to **LLVM IR** using an **implementation registry** (for both built-in and user-defined functions).
- **Two LLVM functions are emitted per Python function:**
  1. the **actual compiled function**
  2. a **wrapper** bridging the **interpreted Python runtime and the compiled Numba runtime**
- The wrapper **unboxes** Python objects into machine representations for arguments and **boxes** return values back into Python objects.

### 4.7 Supporting GPGPUs (page 4)
- Numba **directly exposes the parallel execution model** (similar to **CUDA-C and OpenCL**).
- A function can be decorated as a **GPU kernel** or a **device function**.

| | Detail |
|---|---|
| **Advantage** | **Simple implementation.** GPU back-ends **share most code generation logic with the CPU back-end** |
| **Disadvantage** | **Alters language semantics** to fit the parallel model. Regular Python programmers with no GPU experience may find it **unintuitive** |

**CUDA memory management**
- **Automatic:** an ndarray argument is **transferred to the device** and **copied back after the kernel finishes**. This is **transparent but possibly wasteful**, because Numba **cannot tell whether an array is never modified**.
- **Manual:** **`to_device`** and **`copy_to_host`** give full control.
- **HSA APUs:** **cache-coherent shared memory** between CPU and GPU, so a kernel can consume **any ndarray directly**.

**The paper's CUDA kernel example**
```python
from numba import cuda

@cuda.jit
def copy_array(inp, out):
    blksz = cuda.blockDim.x
    blkid = cuda.blockIdx.x
    tid   = cuda.threadIdx.x
    i = blksz * blkid + tid
    if i < out.size:
        out[i] = inp[i]

# launch kernel
copy_array[griddim, blockdim](inp, out)
```
- Intrinsics for thread identity: **`cuda.blockIdx.x`, `cuda.blockDim.x`, `cuda.threadIdx.x`**.
- **Launch configuration** (number of blocks and threads) uses the **overloaded indexing operator `[ ... ]`**. It mirrors CUDA-C's **`<<<...>>>`** syntax.
- Global index formula: **`i = blockDim.x * blockIdx.x + threadIdx.x`**. The **`if i < out.size`** guard stops extra threads from writing out of bounds.

---

## 5. Pages 4-5: Using LLVM (The Experience Report)

**General verdict:** LLVM provides "a simple API into a high quality compiler back-end with **JIT support readily available**."
- The team could **focus on the front-end** without deep knowledge of **processor instruction sets**.
- Porting to **CUDA and HSA** was **not difficult**, since Numba maps **directly to the GPU execution model** and shares most of the CPU back-end logic.
- LLVM is "arguably the best library for compiler developers," **but there are issues**:

### 5.1 API stability
- **Problem:** LLVM development is fast and its **C++ API changes frequently**.
- **First attempt: `llvmpy`**, a Python binding that mirrored the C++ API. It was **very difficult** to maintain.
- **Solution: `llvmlite`**
  - Uses the **LLVM C API** (more stable) and adds **missing C wrappers** around needed C++ parts.
  - Includes a **pure-Python implementation of the LLVM C++ IRBuilder API**.
  - Builds a **string representation of LLVM IR**, which LLVM then parses and compiles.

### 5.2 Error handling
- LLVM has **no consistent error convention**:
  - some errors are **ignored / unpropagated** (can cause **hard crashes later**)
  - some are **status codes**
  - some trigger an **`assert()`** (a **controlled process crash**)
- **Crashes** (controlled or not) mean the Python binding **cannot raise Python exceptions** as users expect.
- **Error paths are less tested**, so **regressions** sometimes occur.

### 5.3 Managing the ABI
- LLVM has **no abstraction for the application binary interface (ABI)**; the **front-end must handle architecture-specific details**.
- The authors would like **basic C ABI support inside LLVM**.
- **Numba's workarounds:**
  - **Never pass aggregate types** as arguments or return values in low-level code. **Flatten them to scalars** (integers, floats, pointers). This is important for **GPUs, which have more restrictive ABIs**.
  - **Python exceptions in compiled code:** the compiled function's **return value is an error code**, and the **real return value is passed through the first argument**. This is **the same style as the CPython C-API**.

### 5.4 Cross-module linkage
| | Legacy JIT | **MCJIT** (new) |
|---|---|---|
| Lazy compilation | Yes | **No** |
| Function-at-a-time codegen | Yes | **No** |

**Consequences for Numba:**
- Each function must be compiled in **a new LLVM module** and **finalized immediately**.
- If `foo` calls `bar`, **`bar`'s address must be registered with the execution engine *before* `foo` is finalized**, otherwise there is an **unresolved reference**.
- This makes **mutual recursion difficult**.
- **Inlining across functions** is hard too: Numba must keep **references to all LLVM modules** and do **manual cross-module linking**.
- Side effect: **LLVM functions get duplicated in many modules**, which **increases memory use**.
- Future work: investigate whether the new **On Request Compilation (ORC) JIT** helps.

### 5.5 Object cache
**What MCJIT offers:** **callback hooks** for caching compiled code.
1. Before compiling a module, MCJIT calls **`getObject()`**. It returns either a **pointer to existing object code** (e.g. an ELF file) or **null** (compile normally).
2. After compiling, MCJIT calls **`notifyObjectCompiled()`** with the **module reference and a pointer to the object code**.

**Why it was not enough for Numba:**
- It works for **trivial caching** (store object code as-is, as in the Kaleidoscope tutorial [11]).
- Numba needs **extra information** next to the object code:
  1. **Metadata** (timestamp, version number, etc.) to decide whether the cache is **fresh or stale**.
  2. **Non-LLVM data** needed to call the module's functions, similar to a **closure**, made of **arbitrarily complex Python objects**.
- This info lives at a **higher abstraction level than the LLVM module layer**.
- So the authors had to **"turn the callback model upside-down"**: keep the object code in **long-lived variables** so they could save or load it at a natural place and time.

**Authors' recommendation:**
- A **simple imperative API**: **fetch a module's object code** when compiled, and **feed object code** to the engine for a module.
- Callbacks are useful for **uncontrolled external events** (GUI, network). Here compilation is **triggered deterministically** by the application's own calls, so **an imperative API would suit better**.

---

## 6. Page 5: Conclusions (Authors' Own Summary)

1. Numba is a **Python JIT compiler focused on numeric performance**, which is **critical for many scientific applications**.
2. It offers **deferred loop specialization**, **array expression rewrite** and **multiple back-end support** (CPU, CUDA, HSA).
3. The authors **share their experience and feedback on using LLVM**.

**Acknowledgment:** support of the **DARPA XDATA** program.

---

## 7. Quick Revision Sheet

### Key terms

| Term | One-line meaning |
|---|---|
| **JIT (Just-in-Time) compiler** | Compiles code to machine code **at runtime**, when first needed |
| **Function-at-a-time JIT** | Compiles whole functions, not individual traces |
| **`@jit`** | Decorator that marks a function for compilation |
| **LLVM** | Compiler framework that optimizes IR and emits machine code |
| **LLVM IR** | LLVM's low-level intermediate language |
| **llvmlite** | Numba's lightweight Python binding to LLVM (replaced `llvmpy`) |
| **Bytecode** | CPython's stack-machine instruction stream |
| **Basic block** | Straight-line code with one entry and one exit |
| **Phi node** | IR construct that picks a value depending on which block you came from |
| **Numba IR** | Numba's own higher-level IR (control flow + variables) |
| **Type inference** | Working out the type of every value from argument types |
| **Fixed point** | State where repeated inference changes nothing (needed because of loops) |
| **Coercion / unification** | Converting types to a common one (preferring no information loss) |
| **nopython mode** | Fully compiled, no Python runtime, can release the GIL |
| **Object mode** | Fallback where all values are Python objects |
| **GIL** | CPython's global interpreter lock |
| **Loop lifting (deferred loop specialization)** | Extract loops from object-mode functions into their own jittable function |
| **Array expression** | Operators applied to ndarrays; Numba fuses them into one loop |
| **Lowering** | Translating typed Numba IR to LLVM IR |
| **Boxing / unboxing** | Converting between Python objects and raw machine values |
| **Mono-typing** | Each variable has one fixed type (Numba reduces its impact by versioning definitions) |
| **GPGPU** | General-purpose computing on GPUs |
| **NVVM / HLC** | Vendor-specific LLVM versions for NVIDIA / AMD HSA |
| **HSA** | Heterogeneous System Architecture (CPU+GPU shared coherent memory) |
| **ABI** | Binary-level calling conventions (not abstracted by LLVM) |
| **MCJIT** | LLVM's newer JIT (no lazy compilation) |
| **ORC JIT** | "On Request Compilation" JIT, a future option for the authors |
| **Object cache** | Saving compiled object code to reuse across runs |

### All the numbers in the paper

| Item | Value |
|---|---|
| Naive matmul 64x64 | **Numba 463x**, C 453x over CPython |
| Naive matmul 128x128 | **Numba 454x**, C 407x |
| Naive matmul 256x256 | **Numba 280x**, C 263x |
| Naive matmul 512x512 | **Numba 276x**, C 268x |
| Versions benchmarked | Numba **0.20**, CPython **3.4** |
| Integer width limit | up to **64 bits** |
| `axpy` temporaries (NumPy vs Numba) | **2 arrays** vs **1 output array** |
| Function variants emitted per Python function | **2** (compiled + wrapper) |
| Overloads of `bar` in the 4.3 example | **3** (int, float, complex) |
| GPU back-ends | **2** (CUDA via NVVM, HSA via HLC) |

### Five big ideas of the paper
1. **Opt in with `@jit`**: a function is compiled **on first call per argument-type signature**, then cached for reuse.
2. **Types come from the arguments**: local type inference (fixed-point on a data-dependency graph) means **no annotations and no tracing**.
3. **nopython mode is the goal** (fast, GIL-free). **Object mode is the fallback**, rescued by **loop lifting**.
4. **ndarray structure (pointer + shape + strides) lets Numba emit direct pointer arithmetic**, and **array expressions get fused into single loops** with no temporaries.
5. **LLVM is powerful but rough at the edges**: unstable API, inconsistent errors, no ABI help, MCJIT module linkage, callback-only caching.

---

## 8. Self-Test Questions

1. What kind of JIT is Numba (granularity, relationship to the interpreter, tracing)?
2. What does the `@jit` decorator do on the first call versus later calls?
3. Why does the ndarray structure help Numba generate fast code?
4. Name two ways Numba's semantics differ from CPython.
5. What is the difference between nopython mode and object mode? Which can run without the GIL?
6. Why must Numba's bytecode disassembler be tailored to each CPython version?
7. When is a phi node inserted while simulating the bytecode stack?
8. In the `foo` example with `a = 1`, `a = a + 2.5`, `a = a + 2j`, how many definitions of `a` are created and why does that matter?
9. Why does type inference run until a fixed point?
10. What is deferred loop specialization and which bytecode makes loops easy to detect?
11. How does Numba compile `a * x + y` differently from NumPy, and what does it save?
12. Why are two LLVM functions emitted per Python function?
13. What is the advantage and disadvantage of exposing the GPU execution model directly?
14. Why did the authors move from `llvmpy` to `llvmlite`?
15. How does Numba report Python exceptions from compiled code?
16. Why did MCJIT make mutual recursion and inlining harder?
17. Why was MCJIT's callback-based object cache a poor fit, and what did the authors propose instead?
18. How does Numba compare with Psyco, Unladen Swallow, PyPy and Pyston?

<details>
<summary>Answers</summary>

1. **Function-at-a-time** JIT. It is a **library inside CPython** (does not replace the interpreter) and does **no tracing**. The user decorates the functions to compile.
2. First call with a new set of argument types: it **inspects types, runs type inference, compiles a specialized version**. Later calls with the same types **reuse the compiled version**.
3. The ndarray exposes **data pointer, shape and strides**, so Numba can compute element offsets directly and **replace interpreter indirection with loads and stores from pointers**.
4. Any two of: **no big integers** (max 64-bit fixed width), **no runtime polymorphism** (resolved at compile time), **implicit coercion** on assigning a different type to a variable.
5. **nopython:** everything lowered to machine code with no Python runtime. **Object mode:** all values are Python objects and use the C-API. **nopython mode** can run **without the GIL** and in parallel threads.
6. Different CPython versions **change the bytecode instruction set and how syntax is encoded**, and heuristics are needed to recover basic blocks.
7. When the simulated stack is **empty at a pop** (because each basic block is simulated individually). Its incoming values are later connected to the **lingering stack values** of predecessor blocks.
8. **Three** (integer, float, complex), because each assignment visible to all subsequent blocks is a **new definition**. This reduces mono-typing issues, and the three `bar` calls use **different overloads**.
9. The data-dependency graph can contain **cycles due to loops**, so types must be propagated repeatedly until nothing changes.
10. In an object-mode function, Numba **extracts loops into a new `@jit`-like function** that compiles when reached, giving the loop a **second chance to run in nopython mode**. **`SETUP_LOOP`** marks the loop span.
11. NumPy allocates **two arrays** (intermediate product, then sum) in separate passes. Numba **fuses it into one loop** with **one output array**, holding intermediates in **registers**.
12. One is the **actual compiled function**. The other is a **wrapper** that **unboxes** Python arguments to machine values and **boxes** the result back.
13. **Advantage:** simple implementation, **shares most code generation with the CPU back-end**, and lets users exploit hardware-specific features. **Disadvantage:** the **language semantics change** to fit the parallel model, which may be unintuitive for regular Python programmers.
14. Mirroring the **C++ API in Python was very difficult** because the C++ API changes often. `llvmlite` uses the **more stable C API** (plus extra C wrappers) and a pure-Python **IRBuilder** that outputs LLVM IR text.
15. Compiled functions **return an error code**, and the **real return value goes through the first argument**, like the CPython C-API.
16. MCJIT has **no lazy compilation or function-at-a-time codegen**. Each function must be in its **own module and finalized immediately**, and a callee's address must be registered **before** the caller is finalized. Inlining needs **manual cross-module linking** and duplicates functions across modules, **using more memory**.
17. Numba must store **metadata (freshness) and non-LLVM closure-like Python data** that LLVM's layer knows nothing about, forcing them to **invert the callback model**. They proposed a **simple imperative API** to fetch and feed object code.
18. **Psyco** (x86-only, discontinued) and **Unladen Swallow** (LLVM-based, discontinued) are earlier efforts. **PyPy** (own infrastructure) and **Pyston** (LLVM) aim for **full Python**. Numba is **opportunistic and opinionated**: narrow subset, array-oriented, CPU and GPU.

</details>

---

## 9. Practice Code (Modern Python 3 / Current Numba)

> **Modern notes (differences from the 2015 paper):**
> - Today you normally write **`@njit`** (same as `@jit(nopython=True)`). In recent Numba versions, plain `@jit` also defaults to nopython mode, so the silent **object-mode fallback** the paper describes is mostly gone.
> - Loop lifting still exists as an idea but matters less now.
> - The **AMD HSA/ROC back-end** described in the paper has since been dropped from Numba. CUDA remains.
> - The `SETUP_LOOP` bytecode no longer exists in modern Python (removed in 3.8), so Numba's loop detection now relies on control-flow analysis instead.

```python
import time
import numpy as np
from numba import njit, jit, cuda, vectorize

# 1. The paper's first example: compile on first call, per type signature
@njit
def foo(a):
    return a + a

print(foo(2))        # compiles for int64
print(foo(2.5))      # compiles a NEW specialization for float64
print(foo.signatures)  # list of compiled type signatures

# 2. Scalar type evolution (paper section 4.3): one name, three types
@njit
def types_demo():
    a = 1
    a1 = a
    a = a + 2.5      # float
    a2 = a
    a = a + 2j       # complex
    return a1, a2, a

print(types_demo())

# 3. Naive matrix multiplication (the Table 1 benchmark)
def matmul_py(A, B):
    n, m = A.shape
    m2, p = B.shape
    C = np.zeros((n, p))
    for i in range(n):
        for j in range(p):
            s = 0.0
            for k in range(m):
                s += A[i, k] * B[k, j]
            C[i, j] = s
    return C

matmul_nb = njit(matmul_py)

A = np.random.rand(128, 128)
B = np.random.rand(128, 128)

matmul_nb(A, B)  # warm-up: first call includes compile time!

t = time.perf_counter(); matmul_py(A, B);  t_py = time.perf_counter() - t
t = time.perf_counter(); matmul_nb(A, B);  t_nb = time.perf_counter() - t
print(f"python: {t_py:.4f}s  numba: {t_nb:.6f}s  speedup: {t_py / t_nb:.0f}x")

# 4. Array expression fusion (axpy, paper section 4.5.2)
@njit
def axpy(a, x, y):
    return a * x + y

x = np.random.rand(1_000_000)
y = np.random.rand(1_000_000)
axpy(2.0, x, y)  # warm-up

# 5. Inspect what Numba inferred (type inference, section 4.4)
foo.inspect_types()          # prints annotated typed IR per signature

# 6. Look at the bytecode Numba starts from (section 4.1)
import dis
dis.dis(foo.py_func)

# 7. Object mode / loop lifting (explicit, since nopython is now the default)
@jit(forceobj=True, looplift=True)
def mixed(n):
    s = 0
    for i in range(n):       # this loop can be lifted and compiled
        s += i * i
    print("done")            # a Python-object operation outside the loop
    return s

print(mixed(1000))

# 8. Release the GIL for true thread parallelism (nopython mode only)
@njit(nogil=True)
def heavy(n):
    s = 0.0
    for i in range(n):
        s += np.sqrt(i)
    return s

# 9. Cache compiled code on disk (modern answer to the paper's "object cache")
@njit(cache=True)
def cached_fn(x):
    return x * 2

# 10. Eager compilation with an explicit signature
@njit("float64(float64, float64)")
def add(a, b):
    return a + b

# 11. Ufunc creation
@vectorize(["float64(float64, float64)"])
def f_ufunc(a, b):
    return a * b + 1.0

print(f_ufunc(np.arange(5.0), 2.0))

# 12. The paper's CUDA kernel (needs an NVIDIA GPU)
@cuda.jit
def copy_array(inp, out):
    blksz = cuda.blockDim.x
    blkid = cuda.blockIdx.x
    tid = cuda.threadIdx.x
    i = blksz * blkid + tid
    if i < out.size:
        out[i] = inp[i]

# inp = np.arange(1024, dtype=np.float32)
# out = np.zeros_like(inp)
# blockdim = 256
# griddim = (inp.size + blockdim - 1) // blockdim
# copy_array[griddim, blockdim](inp, out)       # auto host<->device transfer
# d_inp = cuda.to_device(inp)                    # manual transfer
# d_out = cuda.device_array_like(inp)
# copy_array[griddim, blockdim](d_inp, d_out)
# result = d_out.copy_to_host()
```

---

## 10. How This Paper Connects to the NumPy 2011 Paper

| NumPy paper (2011) | Numba paper (2015) |
|---|---|
| Array = **data pointer + dtype + shape + strides** | Numba **reads exactly these fields** to compute element offsets in compiled loops |
| **Vectorization** moves loops from Python into pre-written C | **JIT compilation** lets you write the loop in Python and still get C speed |
| **Temporary arrays** are a hidden cost of compound expressions (`x**2 - 3*x + 4`) | **Array expression rewrite** fuses them into one loop with one output |
| Faster still via **Cython/Theano/numexpr** | Numba is a **Cython alternative**: no separate language or boilerplate, just a decorator |
| **Homogeneous typed memory** | The reason **type inference is possible and so effective** |
| CPU-only, in-memory model | Adds **GPU targets** (CUDA, HSA) with the same Python front-end |

**Reading order tip:** read the NumPy 2011 paper first to understand strides and vectorization, then this paper to see how a compiler turns Python loops over those arrays into machine code.

---

*Notes prepared from "Numba: A LLVM-based Python JIT Compiler" (Lam, Pitrou, Seibert, LLVM-HPC2015, ACM, 2015). Notes follow the structure of the NumPy-array (2011) notes. The practice-code section and the "modern notes" reflect current Numba behavior, which differs from the 2015 version described in the paper.*
