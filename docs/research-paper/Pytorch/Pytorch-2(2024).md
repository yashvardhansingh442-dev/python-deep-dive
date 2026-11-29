# PyTorch 2: Faster Machine Learning Through Dynamic Python Bytecode Transformation and Graph Compilation: Detailed Notes

**Lead authors:** Jason Ansel, Edward Yang, Horace He, Natalia Gimelshein, Animesh Jain, Michael Voznesensky, Bin Bao and about 45 others (mostly Meta, plus OpenAI, Quansight, Intel and others); senior authors include Peng Wu and Soumith Chintala
**Published in:** ASPLOS '24 (29th ACM International Conference on Architectural Support for Programming Languages and Operating Systems, Vol. 2), April 27 - May 1, 2024, La Jolla, CA
**DOI:** 10.1145/3620665.3640366
**Code:** inside PyTorch itself: `torch/_dynamo` (TorchDynamo) and `torch/_inductor` (TorchInductor)

**Where it fits in your reading list:** This is item 12 from my first list. It builds on the Transformer paper (attention models are exactly what you compile) and on the NumPy paper (arrays and tensors, strides, views). The paper is a *systems* paper, so it uses compiler words. Simple explanations are added throughout.

---

## 0. One-Paragraph Summary

PyTorch is popular because it is **eager**: your Python code runs line by line, so it is easy to write and debug. The price is speed, because the framework sees only **one operation at a time** and cannot combine (fuse) operations. Earlier tools that tried to capture a whole-model graph (`torch.jit.trace`, `torch.jit.script`, Lazy Tensors, `torch.fx.symbolic_trace`) were either **wrong in some cases**, **all-or-nothing**, or **slow**. This paper introduces **`torch.compile`**, made of two parts:
1. **TorchDynamo:** a **Python-level just-in-time (JIT) compiler** that rewrites Python **bytecode** just before it runs, pulls out chunks of PyTorch operations as an **FX graph**, and **falls back to normal Python** for anything it cannot handle ("graph breaks").
2. **TorchInductor:** the default **compiler backend** that turns those graphs into fast **Triton** (GPU) or **C++/OpenMP** (CPU) code.

Result: **2.27× inference and 1.41× training geometric-mean speedup** on an NVIDIA A100 across **180+ real-world models**, better than six other compilers.

---

## 1. Page 1-2: Abstract and Introduction

### 1.1 Key terms in the abstract

| Term | Simple meaning |
|---|---|
| **torch.compile** | The one-line feature in PyTorch 2 that speeds up a model or function (officially released **March 2023**) |
| **JIT (just-in-time) compiler** | Compiles code while the program is running, not ahead of time |
| **Python bytecode** | The low-level instructions that CPython actually executes (what `.pyc` files contain) |
| **FX graph** | PyTorch's graph format: a list of tensor operations and how data flows between them |
| **Backend** | The compiler that takes an FX graph and makes fast code from it |
| **Triton** | OpenAI's language and compiler for writing GPU kernels in Python-like code |

### 1.2 Headline claims
- TorchDynamo "captures graphs more robustly than prior approaches while adding minimal overhead."
- TorchInductor gives **2.27× inference** and **1.41× training** geometric-mean speedup on an **A100 GPU** across **180+ real-world models**, "which outperforms six other compilers."
- This is a new way to apply compiler optimizations inside **eager-mode frameworks** like PyTorch.

> *Note on "180+":* The three benchmark suites contain 80 + 46 + 62 = 188 models. The 2.27× and 1.41× are aggregate numbers; Table 3 in the paper breaks speedups down per suite and precision.

### 1.3 Eager mode vs graph mode

| | **Eager mode** (define-by-run) | **Graph mode** (define-and-run) |
|---|---|---|
| Examples | PyTorch, JAX | TensorFlow (original), Caffe, Theano, CNTK |
| How it works | The model is **code that runs every time**; ops execute immediately | You **first build a graph**, then **execute** it later |
| Pros | Easy to understand, debug with `print` and `pdb` | The framework sees the whole program, so it can optimize |
| Cons | Sees **one op at a time**, so it cannot fuse or schedule across operators | Awkward to write and debug |

- Researchers "have shown an **overwhelming preference for the eager programming model**." Even graph frameworks moved toward eager (for example TensorFlow Eager).
- **The core problem:** with eager mode the framework "only has visibility of a single operator at a time", so it cannot do **fusion** or **scheduling** across operator boundaries.

### 1.4 Why earlier graph-capture attempts hurt usability
- **Record/replay** (`torch.jit.trace`, `torch.fx`) is **unsound**: it can give wrong behaviour.
- **Python parsing** (`torch.jit.script`) cannot copy all Python's semantics, so it **fails on over half of real-world models**.
- **Lazy evaluation** (Lazy Tensors) has **high runtime overhead** and adds latency to kernel launches.
- An **exclusively graph-mode backend is intractable** for many models, because model authors use things that do not map to graphs: **dictionaries, lists, custom classes, third-party libraries (numpy, logging), disk/network, multiprocessing, exceptions and handwritten kernels**.

### 1.5 The two contributions
1. **TorchDynamo**
   - Hooks into the **CPython frame evaluation API** to **modify bytecode right before execution**.
   - Extracts sequences of PyTorch ops into an **FX graph** and compiles it with a **pluggable backend**.
   - Designed to make **smaller graph fragments that mix with ordinary Python execution**: "the best of both worlds: usability and performance."
2. **TorchInductor**
   - Translates PyTorch programs into **Triton (GPU)** and **C++/OpenMP (CPU)**.
   - Uses a new **define-by-run loop-level IR** so adding new operator lowerings is easy.
   - **Written in Python**, so users can extend it.

### 1.6 Results preview
- TorchDynamo captures **a single whole-program graph for most models** and **gracefully falls back to partial graphs**.
- TorchInductor beats **six other PyTorch compiler backends** on average.
- Evaluation covers **training and inference, CPU and GPU, float32 and float16**, over **three benchmark suites**.

---

## 2. Pages 3-4: Prior Attempts at PyTorch Graph Capture

**Why it is hard:** In graph-mode frameworks the user may only use things the graph can represent. In PyTorch you can put **any Python** in your model: converting tensors to Python values (`.item()`, `.tolist()`), calling numpy, logging, classes, closures, exceptions, control flow. None of that maps cleanly to a fixed graph.

### 2.1 `torch.jit.trace` (record and replay)
- Runs the model on **example inputs** and **records the operations** at the **C++ dispatcher level** to build a TorchScript graph.
- Because it records in C++, it **does not see Python control flow**, so the path through the program is **specialized to the example input**.

**Paper's example:**
```python
def example1(x):
    if len(torch.nonzero(x)) > 1:
        return x + 1
    return x - 1
```
With example input `torch.tensor([0, 0])` (no non-zeros), the trace becomes:
```python
def example1_incorrect_capture(x):
    torch.nonzero(x)
    return x - 1
```
A different input such as `torch.tensor([1, 1])` should take the `x + 1` branch, but the captured graph still returns `x - 1`: **silently wrong**. Non-PyTorch operations (prints, logging, side effects) are also dropped.

### 2.2 `torch.jit.script` (parse the Python AST)
- Builds a TorchScript graph by **parsing Python's AST and doing static analysis**.
- **Sound** (does not produce wrong results) and handles `example1` correctly.
- **Problem:** it is trying to **re-implement all of Python as a static language**. It supports only a **subset**, and it is **all or nothing**: one unsupported feature makes the whole program unusable.
- It works on only **about half of the real-world TorchBench models**, and people reported "weeks or months to 'torchscript' large models."

### 2.3 Lazy Tensors (from PyTorch/XLA, mainly for Google TPUs)
- A **C++-level** capture: every iteration it **defers** operations to build a graph, then sends the graph to the **XLA** compiler. If the graph's **hash** is unchanged, it avoids recompiling.
- Sound and effective, **but**:

| Downside | Explanation |
|---|---|
| **Higher overheads** | Extra graph data structures cost time on top of the normal eager work |
| **Introduced delays** | Eager PyTorch launches the first kernel right away and overlaps CPU work with GPU work. Lazy Tensors does not launch anything until the model code finishes, so CPU and GPU **take turns instead of overlapping** |
| **Recompilation** | Every new graph hash forces recompiling; pathological cases recompile constantly |

- PyTorch/XLA later added a hybrid with TorchDynamo (Lazy Tensors runs **once**, and Dynamo detects when recapture is needed). The paper's XLA results use that hybrid.

### 2.4 `torch.fx.symbolic_trace`
- Introduced the **FX graph format** that TorchDynamo reuses.
- Like `jit.trace` but at the **Python level**: runs your code with **Proxy** objects instead of real tensors and uses the `__torch_function__` hook.
- Better than `jit.trace`: it can **detect many cases** where `jit.trace` is wrong (for example reading sizes or values from a Proxy, or branching on one). But it is still **all-or-nothing** (you must rewrite code that branches on tensors) and **still unsound**:

```python
def example3(x):
    global call_count
    call_count += 1
    return torch.rand(10) + x
```
Captured graph:
```python
def example3_incorrect_capture(x):
    return _tensor_constant0 + x
```
- `torch.rand(10)` did not touch the Proxy, so it ran once during tracing and its **result got burned in as a constant**: no new randomness on later calls.
- The `call_count += 1` side effect was **lost** (it ran once during tracing). Most graph formats have **no concept of a Python global**, so it could not be captured anyway.

### 2.5 `torch.onnx.export`
- Not really graph capture; people confuse it with it. It uses `jit.trace` and `jit.script` internally, so it has **all their limits**, plus conversion can fail where ONNX lacks an operator. The ONNX team was working on a TorchDynamo-based exporter.

### 2.6 Comparison with JAX
- JAX was designed around **XLA** from the start, so programs must **follow XLA's constraints**: for example `jax.jit` does **not support data-dependent Python control flow** and requires **pure functions** (no side effects).
- PyTorch started as eager-only with no compiler constraints, and a **huge corpus of models** now exists that was written without thinking about compilability. TorchDynamo must handle those as they are.

### 2.7 Summary of prior approaches

| Approach | Level | Sound? | All-or-nothing? | Main weakness |
|---|---|---|---|---|
| `jit.trace` | C++ dispatcher | No | n/a | Specializes to the example; drops Python control flow and side effects |
| `jit.script` | Python AST | Yes | Yes | Cannot handle all of Python; fails on about half the models |
| Lazy Tensors | C++ | Yes | No | Runtime overhead, delays, recompiles |
| `fx.symbolic_trace` | Python (Proxy) | No | Yes | Burns in constants; loses side effects |
| ONNX export | via jit | n/a | Yes | Inherits jit limits plus unsupported ops |
| **TorchDynamo** | **Bytecode (JIT)** | **Yes (by guards)** | **No (graph breaks)** | (see Section 3) |

---

## 3. Pages 4-8: TorchDynamo Design and Implementation

### 3.0 The big idea
> Rather than trying to remove or replace Python, **TorchDynamo works with CPython** by JIT compiling Python bytecode. It is a **"Python bytecode to Python bytecode translator"**: it **extracts PyTorch operations** and **replaces them with calls to compiled artifacts** that fuse many operations.

*Analogy:* Imagine a recipe being read aloud step by step. TorchDynamo is a helper who quickly scans the recipe, cuts out the parts that are just "chop, mix, stir" (tensor ops) and packs them into one efficient "super-step", while leaving the weird parts (phone calls, file I/O) to be done the normal way.

(Figure 1 shows the original path `foo() → PyFrameObject → PyCodeObject → _PyEval_EvalFrameDefault` and the modified path with **Guards → cached transformed PyCodeObject → FX graph → user-defined compiler → compiled function**.)

### 3.1 Usage API (`torch.compile`)
Use it on a Module or as a function decorator. Options:

| Option | Meaning |
|---|---|
| **`backend`** | A custom compile function taking a `torch.fx.Graph` and **example inputs**, returning a Python callable. Default: **TorchInductor** |
| **`options`** | Optional dictionary of backend-specific flags |
| **`mode`** | Shorthand: `"default"`, `"reduce-overhead"` or `"max-autotune"` |

Behaviour: a custom **CPython frame evaluation hook** rewrites the bytecode of each executed function. This rewrite is **cached**, but it depends on **dynamic properties** that are rechecked with **guards** on later calls.

### 3.2 CPython frame evaluation hook (PEP 523)
- A **frame** is CPython's data structure for a function call.
- **PEP 523** added an `eval_frame` function pointer to the interpreter, designed for **JIT compilers and debuggers**. By default it points to `_PyEval_EvalFrameDefault` (the main interpreter loop). TorchDynamo replaces it with a loop that JIT compiles frames.

**What the custom eval-frame function does (in order):**
1. **Check if the frame should be skipped**: filename exclusions (standard library, numpy, which contain no PyTorch ops), earlier analysis failures, or cache-size limits. If skipped, run the original bytecode normally.
2. **Check the cache**: if this frame was compiled before, run each entry's **guard function**. If one returns `True`, run the matching cached compiled bytecode.
3. **Symbolic analysis**, instruction by instruction, to extract an **FX graph, guards and side effects**. It can stop partway if it hits an unsupported operation.
4. **Compile the FX graph** with the user-defined `backend`.
5. **Generate and compile one guard function** that returns `True` if the compiled artifact is safe to reuse.
6. If analysis did not reach the end, create **`resume_at_XX` continuation functions** (Section 3.8).
7. **Generate new Python bytecode** that: (1) calls the compiled FX graph; (2) stores and reconstructs the local and stack state; (3) performs the side effects the original code should have had; (4) either returns or does a **graph break** (falls back to the original bytecode and calls the continuation functions).
8. **Install** the new bytecode and guard function in the cache and run it.

### 3.3 Guards
- **What:** checks that re-verify the **dynamic properties** that were assumed during compilation, to decide whether a cached compiled version can be reused.
- One **guard function per transformed code object**. Stored with `_PyCode_SetExtra` (also from PEP 523).
- Guards may refer to variables from **globals, locals or nested data structures**.
- **30 different guard types** at the time of writing: tensor properties, Python types, constants, attributes, dict/list/tuple contents, `nn.Module` instances, **global PyTorch state**.
- The guard system spans **TorchDynamo, AOTAutograd and TorchInductor**. Any layer can add guards. Guards are independent checks; the only interaction is **deduplication**.

*Analogy:* A guard is like a sticky note on a cached answer: "this answer is only valid if the input is a float32 tensor of shape (8, 128) and the model is in eval mode." If the note's conditions fail, recompile.

### 3.4 Symbolic evaluation
The symbolic bytecode evaluator analyzes bytecode and models the effect of each instruction. It tracks:
1. **Stack state**
2. **Local variables**
3. **Exception contexts**
4. **Accumulated FX graph**
5. **Accumulated guards**
6. **Side effects**

- It works **one bytecode at a time** with a handler for every bytecode type.
- Function arguments become **`VariableTracker`** objects; globals and attributes are added lazily.
- **Soundness by induction:** if each bytecode is handled correctly, the whole analysis is correct.
- **Example:** `LOAD_FAST` pushes a local onto the symbolic stack. `BINARY_ADD` pops two symbolic values and pushes a result. If they are tensors, a new **`add` node is added to the FX graph** and a new symbolic tensor pointing at that node is created.

### 3.5 Modeling Python data structures (`VariableTracker` subclasses)

| Class | Represents |
|---|---|
| **TensorVariable** | A `torch.Tensor`. It holds **no real data**, only an `fx.Proxy` into the partial graph and a **"fake" tensor** (metadata without data; see Section 5) |
| **ConstDictVariable / DataClassVariable** | Dicts with constant string keys and any values |
| **ListVariable / TupleVariable** | Lists and tuples, containing any symbolic variables |
| **UserFunctionVariable / UserMethodVariable** | User functions that can be **inlined** (including those with closures) |
| **UserDefinedClassVariable / UserDefinedObjectVariable** | User classes and instances; **lazily specialized** as attributes are accessed, with mutation tracked |

Every `VariableTracker` also carries a **set of guards** (merged by union through operations) and **where it came from**, so it can be loaded or mutated in the output bytecode.

### 3.6 Inlining, control flow and closures

**Inlining:** To get bigger graphs, Dynamo tries to **inline function calls** (including implicit calls like `__getitem__`). It **checkpoints** the symbolic state, recursively analyzes the callee, and **rolls back and creates a graph break** if the callee causes one.

**Control flow:** most is **optimized away by specialization**:
- Looping over a list of `nn.Module`s: **guard that the list doesn't change, then unroll** the loop.
- Branching on a tensor's **type, size or shape**: **guard on that property** and remove the branch.
- **Branching on a tensor's actual value** (cannot be removed): **graph break**. The branch runs in CPython, and analysis resumes after the jump.

**Closures:** (example `lambda z: y + z` where `y` is a captured variable stored in a *cell*)

| Case | How handled |
|---|---|
| Cell created **outside** the captured region | Accessed with `LOAD_DEREF`/`STORE_DEREF`; when inlining, via `fn.__closure__[0].cell_contents`. Mutations tracked like other mutations |
| Cell **created and destroyed inside** the region (most common) | Closure **optimized away statically** |
| Cell created inside but **escapes** the frame (hardest) | All uses inside the region are optimized away; the **needed cells and function objects are created at the very end** in the generated bytecode so callers cannot tell the difference |

### 3.7 Mutation and side effects
- **Strategy:** **defer** all side effects until **after** the FX graph runs, then apply them in generated bytecode. A **side-effects data structure** records what the original code would have done; reads of a pending-mutated value return the pending value.
- A garbage-collection pass removes side effects that never escape. **Multiple writes to the same value collapse into one.**

| Side effect | Handling |
|---|---|
| **Global writes** | `STORE_GLOBAL` (or code that mutates the global in another module if inlined from there) |
| **Attribute writes** | `STORE_ATTR` in output bytecode |
| **Cell/closure writes** | See Section 3.6 |
| **Class construction** | Placeholder symbolic object, inline `__init__`, track attribute mutations; if the object is still live at the end, the output bytecode **creates it bypassing the constructor** and sets attributes |
| **Dict and list mutation** | Guard on the initial state, track all changes symbolically; output bytecode rebuilds the final state and mutates the original. Not needed for lists/dicts that never escape |

(This is exactly what `fx.symbolic_trace` got wrong in `example3`: Dynamo preserves `call_count += 1` and the fresh `torch.rand` call.)

### 3.8 Graph breaks and continuation functions
- When Dynamo meets bytecode it **cannot handle** (for example a call to an external library) it **splits** the function: compile what it has so far, run the unsupported bytecode in plain Python, then **continue analyzing the rest**. The result is **hybrid execution**.
- It creates **continuation functions**:

```python
def resume_at_X(... livevars ...):
    ... restore try/except/stack state ...
    JUMP_ABSOLUTE X
    ... original function bytecode ...
```
Changes from the original: (1) arguments become the **variables live across the break**; (2) a prefix **restores the stack/exception state**; (3) a **`JUMP_ABSOLUTE`** jumps into the middle of the function.

- One continuation function normally; **two** for control flow (every control-flow bytecode has exactly two branches).
- **Why Python functions?** They **recursively trigger TorchDynamo** through the frame evaluation API, so each continuation is treated like any other function.

### 3.9 AOTAutograd (training support)
- TorchDynamo captures the **forward** pass. For training we also need the **backward** pass. Eager PyTorch builds the backward graph dynamically with a **tape-based autograd**.
- **AOTAutograd** (ahead-of-time autograd) turns the forward graph into **forward + backward graphs**, supporting partial program graphs.
- **How:**
  1. Run the eager autograd engine on **fake tensors** and record a **joint forward-and-backward graph**.
  2. Operations that depend on data cannot run on fake tensors, so Dynamo **graph-breaks** on them.
  3. Use a **min-cut algorithm** to **split** the joint graph into separate forward and backward graphs, optimizing **memory use** (and **rematerializing** cheap-to-recompute activations in the backward pass).
- **Also:** applies **decompositions** (map ops to a smaller set of primitive ops) and makes the graph **purely functional** by replacing mutation with functional equivalents.

---

## 4. Pages 8-11: TorchInductor Design and Implementation

### 4.1 Design principles

| Principle | Meaning |
|---|---|
| **PyTorch native** | PyTorch has exposed **strides**, aliasing **views**, and in-place mutation of data and metadata. Inductor uses **similar abstractions** so it supports all of PyTorch with a thin translation layer |
| **Python first** | Most users know Python; Python parts of PyTorch get far more community contributions. Inductor is **written in Python** to be hackable |
| **Breadth first** | Early focus on **many operators, hardware targets and optimizations**, not just ResNet/BERT. Early focus on **training**, since "training is a much harder compiler problem than inference" |
| **Reuse state-of-the-art languages** | Output **Triton** for GPUs (popular, often beats other compilers and libraries) and **C++/OpenMP** for CPUs. Output code is readable by PyTorch users |

### 4.2 Decompositions
- Many PyTorch operators are **decomposed** into simpler ones, using AOTAutograd with a dictionary of desired decompositions. Written as a Python implementation of an op using other ops:

```python
log2_scale = 1 / math.log(2)
@register_decomposition(torch.ops.aten.log2)
def log2(x):
    return torch.log(x) * log2_scale
```
- Applied **recursively until a fixed point**; the decomposition set **must not contain cycles**.
- At the time of writing: **191 decompositions (387 including overloads)**. Most are **backend-independent** and available via `torch._decomp`.

### 4.3 Lowerings and the define-by-run loop-level IR
- **Lowering** = converting the FX graph of PyTorch ops into Inductor's IR. Done by symbolically interpreting the graph with lowering functions, one per op.
- **433 operators (1605 with overloads)** have lowerings. **Unknown ops become fallback kernels** that run the original PyTorch code.
- **Define-by-run IR:** loop bodies are defined by **executable Python code**. This gives the IR the full power of Python and makes lowerings short.

**Figure 2: IR for `torch.log2` on a 2D tensor**
```python
def inner_fn_buf0(index):
    i0, i1 = index
    tmp0 = ops.load("arg0_1", i0 * s1 + i1)
    tmp1 = ops.log(tmp0)
    tmp2 = ops.constant(1.4426950408889634, torch.float32)
    tmp3 = ops.mul(tmp1, tmp2)
    return tmp3

buf0_ir = TensorBox(StorageBox(ComputedBuffer(
    name='buf0',
    layout=FixedLayout('cuda', torch.float32, size=[s0, s1], stride=[s1, 1]),
    data=Pointwise(inner_fn=inner_fn_buf0, ranges=[s0, s1], ...))))
```
- `inner_fn_buf0` describes how to compute **one element** from symbolic coordinates `i0, i1` (SymPy symbols).
- `s0, s1` are SymPy symbols for **sizes and strides**.
- `1.4426950408889634` is `1/ln(2)`, the decomposition from Section 4.2.
- **`TensorBox` / `StorageBox`** mirror `torch.Tensor` / `torch.Storage` to handle views, aliasing and mutation. **`ComputedBuffer`** = a tensor computed by generated code. **`Pointwise`** = data-parallel elementwise computation. The IR also has **`Reduction`** and **`Scatter`**.

**The "virtualized `ops.*` namespace" trick:** the same IR code can do different jobs by **redirecting `ops`**:
- Point `ops` at an **analysis pass** to record memory accesses or value ranges.
- Point it at a **code writer** to generate Triton or C++.
- Use **FX tracing** on these Python functions to transform them.

**The 54 primitive ops** (at the time of writing):
- `ops.load`, `ops.store`: access memory by buffer name and SymPy index.
- `ops.reduction`: reduction happens implicitly inside the write. Types: `argmin, argmax, any, max, min, prod, sum, xor_sum, welford_combine`.
- `ops.index_expr`: turn SymPy index expressions into compute values.
- `ops.indirect_indexing`: turn computed values into SymPy index expressions (new dynamically bound variable).
- `ops.masked`: conditional execution (Triton masks, C++ conditionals).
- `ops.load_seed, ops.rand, ops.randn, ops.randint64`: random numbers.
- The rest: elementwise math.

### 4.4 Scheduling (fusion and memory planning)
**Scheduler node types:**

| Node | Meaning |
|---|---|
| `SchedulerNode` | A normal kernel whose body is generated |
| `ExternKernelSchedulerNode` | Calls to library code or user kernels |
| `NopKernelSchedulerNode` | Does nothing, but adds **dependency edges** for ordering |
| `FusedSchedulerNode` | Two or more `SchedulerNode`s **fused into one kernel** |

- **Dependencies** are built from each kernel's memory reads and writes, annotated with the **symbolic memory address**. This matters for legality: if one kernel writes `buf0` in forward order but a consumer reads it in reverse (`ops.load("buf0", s0 - 1 - i0)`), they **cannot be fused**.

**Fusion is controlled by two functions:**
- **`Scheduler.can_fuse(node1, node2)`**: checks legality (dependencies and more), plus heuristics (for example with `config.aggressive_fusion=False`, nodes that share no memory accesses are not fused) and backend-specific rules (reduction-broadcast-reduction fusion works for Triton but not C++).
- **`Scheduler.score_fusion(node1, node2)`**: ranks possible fusions by: (1) fusion **category** (pointwise/reduction/template); (2) **estimated bytes of memory traffic saved**; (3) **shorter distance** between nodes in the original graph.

**Greedy loop** (repeat until no fusions remain, since fusions can enable more fusions): (1) find all fusion opportunities; (2) score and sort them; (3) for each, re-check legality and apply it, updating pending opportunities to point at the new fused node.

*Why fusion matters (simple explanation):* Without fusion, `y = relu(x * 2 + 1)` reads and writes memory three times (once per op). Fused into one kernel, each element is read once, processed in registers and written once. GPU programs are often limited by **memory traffic**, not math, so this is a big win.

### 4.5 Triton code generation
**Figure 3: generated Triton kernel for the `log2` example**
```python
@pointwise(...)
@triton.jit
def kernel(in_ptr0, out_ptr0, xnumel, XBLOCK : tl.constexpr):
    xoffset = tl.program_id(0) * XBLOCK
    xindex = xoffset + tl.arange(0, XBLOCK)[:]
    xmask = xindex < xnumel
    x0 = xindex
    tmp0 = tl.load(in_ptr0 + x0, xmask)
    tmp1 = tl.log(tmp0)
    tmp2 = 1.4426950408889634
    tmp3 = tmp1 * tmp2
    tl.store(out_ptr0 + x0, tmp3, xmask)
```
- Each program instance handles a **block of `XBLOCK` elements**; a **mask** handles the tail when the count is not a multiple of `XBLOCK`.
- Codegen **simplifies indexing** (here the 2D strided load becomes a contiguous load) and does **common subexpression elimination (CSE)** with a cache while printing lines (variables named `tmp*`).
- The **`@pointwise` decorator** adds boilerplate for **block size heuristics, auto-tuning and ahead-of-time compilation**; the decorator type is the kernel type (pointwise, reduction or template).

**Reductions have two modes:**
- **Small reductions:** a **persistent reduction**: the whole reduction is loaded in one block and kept in registers/shared memory; maps directly to Triton reduction operators.
- **Large reductions:** a **loop** using a whole block as an accumulator, with a Triton reduction at the end.

**Matmuls and convolutions:** use a **template system** mixing handwritten and generated Triton, written in **Jinja** with helpers for Inductor's codegen.

### 4.6 C++ code generation (CPU)
- Generates **C++ with OpenMP**. Two variants:
  - **Vectorized:** tiling, mapping ops to `at::vec::Vectorized` (16 elements at a time, multiple SIMD instruction sets, same as standard PyTorch kernels).
  - **Non-vectorized:** standard C++ with many STL functions.
- Both parallelize with **`#pragma omp for`**, with heuristics for how many loop levels to parallelize. Reductions use the **OpenMP reduction annotation** if the reduction loop is parallelized, otherwise a loop with an accumulator.

### 4.7 Wrapper codegen
- Generates the code that **calls the kernels** (Triton, C++, external), computes **tensor sizes**, and handles **memory allocation and deallocation**.
- Two implementations: **Python wrapper** (more flexible, handles corner cases) and **C++ wrapper** (lower overhead).
- **`mode="reduce-overhead"`** uses **CUDA Graphs** (record and replay kernel launches at the driver level) to remove wrapper overhead entirely. Used only when **safe** and automatically disabled in some cases (for example **dynamic shapes**, non-CUDA tensors).

### 4.8 Related deep learning compilers
- **Triton** was chosen because it can generate kernels **faster than handwritten libraries** (cuDNN, cuBLAS, CUTLASS) with simple input code. Many compilers just call those libraries.
- **Halide-inspired** designs (TVM, nvFuser, NNC) separate **semantics** from a **scheduling language**; much research on searching schedule spaces (Ansor, etc.).
- **XLA** (TensorFlow, JAX; HLO is a standard for TPUs), the **MLIR** ecosystem (IREE, now part of OpenXLA); the latest Triton also uses MLIR internally.

---

## 5. Pages 11-12: Dynamic Shapes

### 5.1 The problem
Most compilers assume **static shapes**: a compiled program works for **one specific set of input shapes** and **recompiles** if any shape changes. That breaks down when:

| Situation | Example |
|---|---|
| **Varying dimensions** | Batch size (adaptive batching in an inference service) or sequence length (padding only to the longest in a batch) |
| **Data-dependent output shapes** | Detection models generating a variable number of bounding boxes |
| **Sparse representations** | Sparse/jagged tensors, graph neural networks, where sizes depend on structure |

**Design choice:** **no dynamic rank** (programs whose tensors change number of dimensions are not supported), because it is rare and avoids reasoning over symbolic lists of shapes.

### 5.2 Symbolic shape guards (Section 5.1 of the paper)
- Dynamo uses **straight-line traces**. For dynamic shapes it keeps the same philosophy: **pick one branch and specialize** (with a guard), rather than capture both branches.
- It keeps a **size hint** per symbolic size: the **concrete value on the first input** that triggered compilation. When code branches on a shape, it **consults the hint**, takes that branch, and **adds a guard**.
- This keeps symbolic formulas simple (no conditionals) but needs a more complex guard system.

**Paper's example:**
```python
def f(x, y):
    z = torch.cat([x, y])
    if z.size(0) > 2:
        return z.mul(2)
    return z.add(2)
```
- Compiled IR is either `torch.cat([x, y]).mul(2)` or `.add(2)` (the `if` is flattened away).
- To know which branch we're in we need `z.size(0)`, an **intermediate**. Because Dynamo must know **up front** whether a compiled trace is valid (**no bailouts**), the guard must be expressed in terms of the **inputs**: `x.size(0) + y.size(0)`.
- This is done with **meta functions** for every operator: they propagate sizes without computing. Coverage: **2657 of 3028** ops (including overloads); custom ops can define their own.

### 5.3 Optimizing dynamic-shape reasoning
- **No user annotation needed by default:** assume **inputs may be dynamic, weights are static**, and infer real dynamism by stepping through the model. Option **`assume_static_by_default`** treats all input dims as static unless marked with **`mark_dynamic(tensor, dim)`**.
- **0/1 specialization:** sizes of **0 or 1** are treated as **constants** (with a guard), not symbols, because PyTorch constantly tests for zero (contiguity) and **1 matters for broadcasting**. Any symbolic variable is known **not to equal 0 or 1**, so tests against 0/1 evaluate to false with no extra guard.
- **Incremental simplification** of symbolic expressions as guards add facts (unification, divisibility), plus **SymPy** to decide if a guard is already statically known (then drop it).

### 5.4 Hint-free (unbacked) symbolic integers
- **Unbacked** symbolic ints appear when a size comes from a **data-dependent op** like `.nonzero()` or `.item()`: no hint exists. **Control flow on them is illegal**, so Dynamo **graph-breaks**.
- Too many graph breaks would hurt, so improvements include:
  1. **Avoid recomputing tensor properties needlessly** (for example `empty_strided` sorts strides, creating many guards, but `empty` is guaranteed non-overlapping and dense).
  2. Make precomputed properties **lazy**, so unused ones do not add guards.
  3. Offer **`constrain_range`** so users can bound a size from above and below.

---

## 6. Pages 12-15: Experimental Results

### 6.1 Setup
- **Benchmark suites:**

| Suite | Models | Notes |
|---|---|---|
| **TorchBench** | 80 | Diverse set from highly cited open-source projects (ranked by Papers with Code) |
| **HuggingFace** | 46 | Transformer models; representative models from every category |
| **TIMM** | 62 | Vision models (PyTorch image models) |

- **Hardware:** NVIDIA **A100** GPU, CUDA 11.6, **Intel Xeon 8275CL** CPU.
- **Method:** repeated **100 times**, **3 warm-up** iterations; **30-minute timeout per model** counted as a failure.
- **TorchInductor** was run from a **PyTorch nightly of 8/30/2023** with **max-autotune, freezing and cudagraphs** enabled.
- **Other backend versions:** nvFuser 2.0, NNC 2.0, Hidet 0.2.2, TVM 0.11.1, ONNX Runtime 1.14.1, PyTorch/XLA 2.1.
- **Training measurement:** one step of forward + backward, **excluding the optimizer**.
- Benchmarking code is open source; a daily-updated performance dashboard exists.

### 6.2 Can it capture graphs? (Table 1; float32 inference, A100)

| | TorchBench | HuggingFace | TIMM |
|---|---|---|---|
| Model count | 80 | 46 | 62 |
| **Works with TorchDynamo** | 74 (93%) | 46 (100%) | 62 (100%) |
| Works with TorchScript | 36 (45%) | 0 (0%) | 61 (98%) |
| Operators captured | 91.8% | 99.8% | 100% |
| Mean operators per graph | 252.8 | 612.6 | 450.7 |
| Mean graphs per model | 21.1 | 7.7 | 1 |
| Models with **0 graph breaks** | 52 (70%) | 41 (89%) | 62 (100%) |
| Models with 1-9 graph breaks | 6 (8%) | 1 (2%) | 0 (0%) |
| Models with 10+ graph breaks | 16 (22%) | 4 (9%) | 0 (0%) |

- TorchScript fails on **every HuggingFace model** because they return a **`ModelOutput`** container class it does not support. TIMM maintainers adapted TIMM for TorchScript, which is why it works there.
- **TorchBench is the most representative** for graph-capture comparison (diverse sources): Dynamo works on **more than twice as many models** as TorchScript.
- **Most common reasons for graph breaks:** (1) **non-PyTorch libraries such as numpy**; (2) **conversion to Python types** like `tolist()`; (3) **data-dependent control flow**. (numpy compilation support exists but was not enabled in this experiment.)
- Even with breaks, typical graphs have **hundreds of operators**.

### 6.3 Overhead of graph capture (Table 2; float32 TorchBench on **V100**)
Same kernels as eager, so the slowdown is **capture cost only** (geometric mean slowdown minus 1, steady state):

| Method | Inference overhead | Training overhead |
|---|---|---|
| **TorchDynamo** | **5%** | **1%** |
| Lazy Tensors | 38% | 90% |
| Lazy Tensors + cross-iteration pipelining | 31% | 86% |

- Lazy Tensor overheads vary a lot by model. With pipelining in training: about one third of models are under 10%, one third between 10% and 66%, one third between 66% and **1759%**.
- **Cross-iteration pipelining** overlaps capture of iteration N with execution of N−1, but helps little: for small or op-heavy models **capture itself** is the bottleneck.
- Code like `if torch.any(torch.isnan(x))` or `print(loss.item())` **forces a flush** in Lazy Tensors (it needs a real value, but the tensor is not computed yet), which stalls the CPU and defeats pipelining. This is fast in eager mode.

### 6.4 TorchInductor speedups (Table 3; geometric-mean speedup over eager, only working models counted)
All backends use **TorchDynamo as the front end**, so they receive the **same graphs and the same capture overhead**. "None" means **TorchDynamo only** (no optimization): it measures Dynamo's own overhead.

**A100 GPU, float32, inference** (speedup; models working / total):

| Backend | TorchBench | HuggingFace | TIMM |
|---|---|---|---|
| None (Dynamo only) | 0.95× (74/74) | 1.01× (46/46) | 1.00× (62/62) |
| **TorchInductor** | **2.73×** (74/74) | **1.47×** (46/46) | **2.48×** (62/62) |
| nvFuser | 1.23× (53/74) | 1.09× (38/46) | 1.16× (57/62) |
| NNC | 1.12× (53/74) | 0.98× (21/46) | 1.02× (57/62) |
| PyTorch/XLA | 0.80× (57/74) | 1.03× (33/46) | 1.24× (53/62) |
| ONNX Runtime | 0.86× (34/74) | 0.84× (21/46) | 0.92× (29/62) |
| TVM | 0.16× (41/74) | 0.09× (22/46) | 0.13× (37/62) |
| Hidet | 0.54× (15/74) | N/A (0/46) | 0.30× (5/62) |

**A100 GPU, float32, training:**

| Backend | TorchBench | HuggingFace | TIMM |
|---|---|---|---|
| None | 0.99× | 0.98× | 1.00× |
| **TorchInductor** | **1.38×** (58/59) | **1.24×** (46/46) | **1.38×** (62/62) |
| nvFuser | 1.04× | 1.09× | 1.03× |
| NNC | 1.03× | 0.94× | 0.96× |
| PyTorch/XLA | 0.73× | 0.98× | 1.11× |

(ONNX Runtime, TVM and Hidet are **inference-only** in these experiments.)

**TorchInductor in the other configurations:**

| Configuration | Mode | TorchBench | HuggingFace | TIMM |
|---|---|---|---|---|
| A100, float16 | Inference | 2.59× | 1.91× | 2.77× |
| A100, float16 | Training | 1.50× | 1.45× | 1.50× |
| Xeon CPU, float32 | Inference | 1.39× | 2.54× | 2.55× |
| Xeon CPU, float32 | Training | 1.35× | 1.36× | 1.42× |

**Reading the comparison:**
- **TorchInductor is faster than the other backends in most cases** and **works on nearly all models**.
- **nvFuser and NNC** cluster around **1×** because they reuse eager PyTorch kernels and only generate code for a subset of ops.
- **PyTorch/XLA** has varied performance (big wins on some, big losses on others); better for float16 GPU inference and vision (TIMM). On CPU it is slow (about 0.2-0.4×).
- **ONNX Runtime, TVM, Hidet** are inference-only and **fail on many models** (missing operators and other issues). On CPU, ONNX Runtime has 5 models above 8× (versus 1 for TorchInductor), but **more than half of models slow down**. On GPU, TVM and Hidet slow down all but 4 and 2 models. TVM on CPU can be great for some models and terrible for others (it would have been second fastest on TorchBench CPU inference if the bad cases were excluded).
- **Dynamo-only overhead** is small: about 0.95× to 1.06×.

### 6.5 Where do TorchInductor's speedups come from? (Table 4 ablation)
HuggingFace, float16, A100. Remove one optimization at a time; geometric-mean speedup over eager (difference in parentheses):

| Configuration | Inference | Training |
|---|---|---|
| **All optimizations** | **1.91×** | **1.45×** |
| Without loop/layout reordering | 1.91× (−0.00) | 1.28× (−0.17) |
| Without matmul templates | 1.85× (−0.06) | 1.41× (−0.04) |
| Without parameter freezing | 1.85× (−0.06) | 1.45× (−0.00) |
| Without pattern matching | 1.83× (−0.08) | 1.45× (−0.00) |
| Without cudagraphs | 1.81× (−0.10) | 1.37× (−0.08) |
| Without fusion | 1.68× (−0.23) | 1.27× (−0.18) |
| Without inlining | 1.58× (−0.33) | 1.31× (−0.14) |
| **Without fusion and inlining** | **0.80× (−1.11)** | **0.59× (−0.86)** |

**Takeaways:**
- **Combining kernels (inlining + fusion) is the biggest source of speedup**: fewer kernels means less memory traffic since values can be reused without a round trip to memory.
  - **Inlining** (during lowering): duplicates the body of pointwise kernels into their consumers when thresholds are met.
  - **Fusion** (during scheduling): combines the remaining kernels, including horizontal consumer/consumer fusions.
- **Without both, Inductor is slower than eager** (0.80× and 0.59×). Reason: decompositions break big optimized ops into many small primitives, and **fusion is what recombines them to get back to 1×**.
- **The other optimizations:**
  1. **Loop/layout reordering:** a voting algorithm reorders loops and changes data layouts to match usage (matters most for **training**).
  2. **Matmul templates:** Triton templates with **pointwise epilogue fusion** instead of cuBLAS/cuDNN; an autotuner (from `mode="max-autotune"`) decides when to use them.
  3. **Parameter freezing** (inference only): constant-folds parts of the model that depend only on parameters.
  4. **Pattern matching:** graph-level peephole rewrites before lowering.
  5. **Cudagraphs:** lowers kernel-launch overhead at the CUDA driver level, used automatically when safe and enabled.

---

## 7. Page 15: Conclusions

- TorchDynamo and TorchInductor deliver speedups from graph compilation **while keeping the flexibility and usability of eager mode**.
- Goal: let researchers and practitioners **tackle larger and more complex machine learning problems** with greater efficiency and flexibility.

---

## 8. Pages 15-17: Artifact Appendix (How to Reproduce)

- **Source:** inside PyTorch (BSD-3 license): `torch/_dynamo`, `torch/_inductor`. Benchmark scripts: `benchmarks/dynamo`.
- **Hardware used:** A100 (SM80+, 40GB+ memory recommended; most benchmarks run with less) and Xeon 8275CL; CPU results run without a GPU.
- **Software:** recent Linux, NVIDIA drivers, matching CUDA, gcc/g++, Miniconda, PyTorch, `pandas`, `scipy`, `psutil`, `tqdm`. About **50 GB** disk. About 1 hour setup. Most experiments take **under a day per backend and configuration**; the full set takes **weeks**.

**Install (release/2.1 branch):**
```bash
conda create --name=pt2 python=3.10
conda activate pt2
conda install pandas scipy psutil tqdm
conda install pytorch torchvision torchaudio pytorch-cuda=12.1 -c pytorch -c nvidia
git clone --recursive --branch=release/2.1 https://github.com/pytorch/pytorch
cd pytorch
```

**Reproduce HuggingFace float16 GPU inference with TorchInductor:**
```bash
TORCHINDUCTOR_MAX_AUTOTUNE=1 ./benchmarks/dynamo/huggingface.py \
  --performance --no-skip \
  -dcuda --float16 --inference \
  --inductor --freezing \
  --output=`pwd`/results.csv
```
Expect **46 entries** (one per model), all working (failures show as zero speedup), with a geometric mean close to the paper's.

**Customize:** swap `huggingface.py` for `timm_models.py` or `torchbench.py`; `-dcuda` → `-dcpu`; `--float16` → `--float32` or `--amp`; `--inference` → `--training`; `--inductor` → `--backend=eager` (for "None"), `--backend=nvfuser`, `nnc`, `onnxrt`, `tvm`, `hidet`, or `--xla`.

**Notes in the paper:** speedups and model coverage **have improved in newer PyTorch versions** than the paper's numbers, so use the latest version for future comparisons.

---

## 9. Quick Revision Sheet

### 9.1 The pipeline in one picture (words)

```
Your Python code
   │   (CPython calls a function)
   ▼
TorchDynamo  ── PEP 523 frame hook ── reads bytecode symbolically
   │      produces: FX graph + guards + side effects
   │      (unsupported stuff → graph break → runs in normal Python,
   │       rest continues in a resume_at_X function)
   ▼
AOTAutograd  ── forward + backward graphs, decompositions, functionalization
   ▼
TorchInductor
   │  lowering → define-by-run loop-level IR (54 ops)
   │  scheduling → fusion, memory planning
   ▼
Codegen: Triton (GPU) | C++/OpenMP (CPU) + wrapper code (CUDA Graphs optional)
   ▼
Compiled function (cached; reused while guards pass)
```

### 9.2 Key terms

| Term | Meaning |
|---|---|
| **Eager mode** | Run ops immediately as Python executes |
| **Graph capture** | Recording the ops of a model as a graph |
| **Bytecode** | Low-level instructions executed by CPython |
| **PEP 523** | Python enhancement that added the frame evaluation API |
| **FX graph** | PyTorch's graph IR (nodes = ops) |
| **Guard** | A runtime check that a cached compilation is still valid |
| **Graph break** | A point where Dynamo stops capturing and runs ordinary Python |
| **Continuation function (`resume_at_X`)** | A generated function that resumes the rest of a function after a graph break |
| **VariableTracker** | Dynamo's symbolic stand-in for Python values |
| **Fake tensor** | Tensor with metadata but no data, used for tracing |
| **AOTAutograd** | Generates forward and backward graphs ahead of time |
| **Decomposition** | Rewriting a complex op as simpler ops |
| **Lowering** | Converting FX ops to Inductor IR |
| **Define-by-run IR** | IR whose loop bodies are executable Python functions |
| **Fusion** | Merging kernels to cut memory traffic |
| **Inlining** | Copying a pointwise kernel's body into its consumers |
| **Triton** | Python-like GPU kernel language and compiler |
| **CUDA Graphs** | Record and replay kernel launches to remove launch overhead |
| **Symbolic shape / size hint** | A size treated as a variable, plus its concrete value from the first run |
| **Unbacked symint** | A symbolic size with no known value (from `.item()`, `.nonzero()`) |
| **Meta function** | Computes output shapes without running the op |
| **Geometric mean speedup** | Average of ratios (the right way to average speedups) |

### 9.3 Key numbers

| Fact | Value |
|---|---|
| `torch.compile` release | March 2023 (PyTorch 2) |
| Headline speedup (A100) | 2.27× inference, 1.41× training (180+ models) |
| Guard types | 30 |
| Decompositions | 191 (387 with overloads) |
| Lowerings | 433 ops (1605 with overloads) |
| IR primitive ops | 54 |
| Meta function coverage | 2657 of 3028 ops |
| Models that work with Dynamo (TorchBench / HF / TIMM) | 93% / 100% / 100% |
| TorchScript on the same | 45% / 0% / 98% |
| Dynamo overhead | 5% inference, 1% training |
| Lazy Tensors overhead | 38% inference, 90% training |
| Biggest ablation effect | Remove fusion + inlining: 0.80× and 0.59× (slower than eager) |

### 9.4 Five big ideas of the paper
1. **Compile at the bytecode level and keep Python:** hook CPython's frame evaluation (PEP 523), extract tensor ops into FX graphs, and run everything else normally.
2. **Guards + caching make it sound:** specialize on what you saw, check on later calls, recompile only when guards fail.
3. **Graph breaks instead of all-or-nothing:** partial graphs and continuation functions give robustness; most models capture as one graph.
4. **TorchInductor:** a Python-written compiler with a define-by-run IR, aggressive **fusion and inlining**, and **Triton/C++** output, which brings the largest gains.
5. **Dynamic shapes** via symbolic sizes, hints, 0/1 specialization and meta functions, so changing batch size or sequence length does not force constant recompilation.

---

## 10. Self-Test Questions

1. What is the main drawback of eager mode that `torch.compile` addresses?
2. Why is `torch.jit.trace` unsound? Explain with the `example1` function.
3. What does "all-or-nothing" mean for `torch.jit.script`? About how often did it work on TorchBench?
4. What are the three downsides of Lazy Tensors?
5. What went wrong with `torch.rand(10) + x` in `fx.symbolic_trace`?
6. What is PEP 523 and how does TorchDynamo use it?
7. List the main steps of Dynamo's custom eval-frame function.
8. What is a guard? Name some things guards check.
9. What does `VariableTracker` do? What does `TensorVariable` store?
10. How does Dynamo handle a loop over a list of `nn.Module`s? How does it handle branching on a tensor's value?
11. How does Dynamo deal with side effects like global writes?
12. What is a graph break and what is a continuation function?
13. What is AOTAutograd's role in training, and why does it use fake tensors and a min-cut algorithm?
14. What are the four design principles of TorchInductor?
15. What is a decomposition? Give the `log2` example.
16. What is meant by a "define-by-run" IR, and what does the virtualized `ops.*` namespace allow?
17. How does the scheduler decide which kernels to fuse?
18. Why can two kernels be unfusable even if they are adjacent? Give the reverse-read example.
19. What two modes exist for Triton reduction kernels?
20. What is `mode="reduce-overhead"`, and when is it disabled?
21. What are size hints and why does Dynamo need meta functions for dynamic shapes?
22. What is 0/1 specialization and why is it used?
23. What causes unbacked symbolic integers, and why do they force graph breaks?
24. How much overhead does TorchDynamo add compared with Lazy Tensors?
25. According to the ablation, which optimization contributes the most, and why is Inductor slower than eager without it?

<details>
<summary>Answers</summary>

1. Eager mode only sees one operator at a time, so it cannot do cross-operator optimizations like fusion and scheduling.
2. It records at the C++ dispatcher level on example input and misses Python control flow. With `torch.tensor([0, 0])` it records only the `x - 1` branch, so a later input like `[1, 1]` wrongly goes through `x - 1` instead of `x + 1`.
3. Any unsupported Python feature makes the whole program unusable. It worked only about half the time (36 of 80 TorchBench models, 45%).
4. Higher overheads, introduced delays (no kernel launched until the model code finishes, serializing CPU and GPU), and frequent recompilation when the graph hash changes.
5. The random call was run once during tracing and its result was burned into the graph as a constant (and the `call_count` side effect was lost), so later calls reuse the same "random" values.
6. PEP 523 adds a frame evaluation API to CPython (an `eval_frame` pointer). Dynamo replaces the default eval function with its own that compiles Python frames, rewriting bytecode before it runs.
7. Check skip rules; check cache and run guards; symbolic analysis to get an FX graph, guards and side effects; compile the graph with the backend; generate a guard function; generate continuation functions if needed; generate new bytecode (call graph, restore state, apply side effects, return or graph break); install in cache and run.
8. A runtime check that a cached compiled artifact is still valid. Examples: tensor properties, Python types, constants, attributes, dict/list/tuple contents, `nn.Module` instances, global PyTorch state (30 types in all).
9. It models Python values symbolically during analysis. `TensorVariable` stores an `fx.Proxy` pointing into the partial FX graph and a fake tensor (metadata only), not real data.
10. It guards that the list doesn't change and unrolls the loop. For control flow on a tensor's value it inserts a graph break, runs the branch in CPython, and resumes analysis after the jump.
11. It defers side effects until after the FX graph runs, tracking them in a side-effects structure, then generates output bytecode (for example `STORE_GLOBAL`) that applies them; multiple writes to the same value collapse into one.
12. A graph break is where Dynamo cannot continue capturing (unsupported bytecode) so it compiles the partial graph, runs that bytecode in Python, and continues. A continuation function (`resume_at_X`) is a generated function that resumes the remainder of the original function right after the break.
13. It produces forward and backward graphs ahead of time by running eager autograd on fake tensors to record a joint graph (data-dependent ops cause graph breaks), then splits it with a min-cut algorithm to minimize memory use and allow rematerialization.
14. PyTorch native, Python first, breadth first, reuse state-of-the-art languages (Triton and C++/OpenMP).
15. Rewriting a complex operator in terms of simpler ones so fewer need lowerings; for example `log2(x)` becomes `torch.log(x) * (1/math.log(2))`.
16. The loop bodies are defined with executable Python code. Redirecting `ops.*` lets the same IR be used for analysis (recording memory accesses), code generation (Triton or C++), or transformation.
17. Greedy loop: find all fusion opportunities, score them (category, estimated memory traffic saved, distance in the graph), sort, apply each if still legal; repeat until nothing more fuses. `can_fuse` checks legality and heuristics.
18. Dependencies on symbolic memory addresses: if one kernel writes a buffer in forward order and the consumer reads it in reverse order (`ops.load("buf0", s0 - 1 - i0)`), fusion would be illegal.
19. Persistent reduction (whole reduction in one block, kept in registers/shared memory) for small reductions, and a loop with a block-sized accumulator for large reductions.
20. It uses CUDA Graphs to remove wrapper overhead (record and replay kernel launches). It is disabled automatically when unsafe, for example with dynamic shapes or non-CUDA tensors.
21. A size hint is the concrete size from the first input. Branches on shapes use hints to pick a branch and add a guard. Meta functions propagate sizes without computing so guards can be expressed in terms of inputs (for example `x.size(0) + y.size(0)`).
22. Sizes of 0 or 1 are treated as constants with a guard instead of symbols, because PyTorch frequently tests them (contiguity, broadcasting). Any symbolic size is known not to be 0 or 1.
23. They come from data-dependent ops such as `.nonzero()` or `.item()` where the value is unknown. Control flow on an unknown value is illegal, so Dynamo graph-breaks.
24. TorchDynamo: about 5% for inference and 1% for training; Lazy Tensors: 38% and 90%.
25. Fusion and inlining together (removing both gives 0.80× and 0.59×, below eager). Decompositions split big ops into many primitives, and fusion recombines them to recover eager-level performance.

</details>

---

## 11. Try It Yourself (Modern PyTorch 2.x)

> The API has grown since the paper (for example `fullgraph`, `dynamic`, logging flags). Names below are from recent PyTorch versions; check the current docs if something differs. Items marked *(not in the paper)* are extras.

```python
import math
import torch

# ---------- 1. The basic one-liner ----------
def f(x):
    return torch.log(x) * (1 / math.log(2))        # the paper's log2 decomposition

compiled_f = torch.compile(f)                       # mode="default", backend="inductor"
x = torch.rand(1024, 1024)
print(torch.allclose(f(x), compiled_f(x)))          # True; first call compiles (slow), later calls are fast

# Modes from the paper
fast_small = torch.compile(f, mode="reduce-overhead")   # CUDA Graphs (GPU)
autotuned  = torch.compile(f, mode="max-autotune")      # tries Triton templates, autotuning

# ---------- 2. Use it as a decorator on a model ----------
class Net(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.fc1 = torch.nn.Linear(256, 512)
        self.fc2 = torch.nn.Linear(512, 10)
    def forward(self, x):
        return self.fc2(torch.relu(self.fc1(x)))

model = torch.compile(Net())
out = model(torch.randn(32, 256))

# ---------- 3. Write your own backend: see the FX graph Dynamo captures ----------
def my_backend(gm: torch.fx.GraphModule, example_inputs):
    print("Captured FX graph:")
    gm.graph.print_tabular()          # the list of ops, as in the paper's FX graph
    return gm.forward                 # run the graph unmodified (no optimization)

g = torch.compile(lambda a, b: torch.relu(a + b) * 2, backend=my_backend)
g(torch.randn(4), torch.randn(4))

# ---------- 4. The paper's example1: correct under torch.compile ----------
def example1(x):
    if len(torch.nonzero(x)) > 1:     # data-dependent control flow
        return x + 1
    return x - 1

ce1 = torch.compile(example1)
print(ce1(torch.tensor([0, 0])))      # x - 1 branch
print(ce1(torch.tensor([1, 1])))      # x + 1 branch (correct, unlike jit.trace)
# (torch.jit.trace would silently return x - 1 for both inputs)

# ---------- 5. The paper's example3: side effects are preserved ----------
call_count = 0
def example3(x):
    global call_count
    call_count += 1
    return torch.rand(10) + x

ce3 = torch.compile(example3)
a = ce3(torch.zeros(10)); b = ce3(torch.zeros(10))
print(call_count, torch.equal(a, b))  # 2 False  (counter updated, fresh randomness each call)

# ---------- 6. See graph breaks (reason: .item() needs a real value) ----------
def with_break(x):
    y = x * 2
    if y.sum().item() > 0:            # tensor -> Python value: data-dependent control flow
        return y + 1
    return y - 1

explanation = torch._dynamo.explain(with_break)(torch.randn(8))
print(explanation)                    # lists graph count, graph breaks and reasons (output format varies by version)

# ---------- 7. Guards and recompilation: change shapes and watch ----------
# Run this script with:  TORCH_LOGS="recompiles,graph_breaks" python script.py
h = torch.compile(lambda t: t * 2 + 1)
for n in [8, 8, 16, 32]:              # shape changes can trigger recompiles (guards fail)
    h(torch.randn(n))

# ---------- 8. Dynamic shapes ----------
hd = torch.compile(lambda t: t * 2 + 1, dynamic=True)     # symbolic sizes from the start (not in the paper's API list)
for n in [8, 16, 32]:
    hd(torch.randn(n))
# or mark a specific dim (mentioned in the paper):
t = torch.randn(10, 4)
torch._dynamo.mark_dynamic(t, 0)

# ---------- 9. Look at generated code (Triton on GPU / C++ on CPU) ----------
# Run with:  TORCH_COMPILE_DEBUG=1 python script.py
# Generated kernels are saved under a torch_compile_debug/ folder.

# ---------- 10. Measure the speedup yourself ----------
import time
def bench(fn, x, iters=100):
    fn(x)                                   # warm up (compilation happens here)
    t0 = time.perf_counter()
    for _ in range(iters):
        fn(x)
    # On GPU add: torch.cuda.synchronize() before reading the clock
    return (time.perf_counter() - t0) / iters

def chain(x):                               # many pointwise ops: ideal for fusion
    return torch.sigmoid(torch.relu(x * 2 + 1) - 0.5) * torch.tanh(x)

x = torch.randn(4096, 4096)
print("eager   :", bench(chain, x))
print("compiled:", bench(torch.compile(chain), x))
```

**Suggested exercises:**
1. Compile a single `Linear + ReLU + Linear` block and compare timings in eager vs compiled mode on CPU, then on GPU if you have one.
2. Use `TORCH_LOGS="graph_breaks"` on code containing `print(x.item())` and see the break. Remove the `.item()` and confirm it disappears.
3. Try `TORCH_COMPILE_DEBUG=1` and open a generated Triton or C++ file for the `chain` function. Compare it with Figure 3 in the paper.
4. Reimplement the paper's `log2` decomposition idea: write `my_log2(x) = torch.log(x) * (1/math.log(2))` and check it matches `torch.log2`.
5. Build a tiny custom backend that counts how many `call_function` nodes are in the captured graph.

---

## 12. Reading Order for Your Papers

| Order | Paper | You learn |
|---|---|---|
| 1 | NumPy array (2011) | How arrays work in memory |
| 2 | Array programming with NumPy (2020) | NumPy's role and the array-protocol ecosystem |
| 3 | SciPy 1.0 (2020) | The algorithm layer |
| 4 | pandas (2010) | Labelled tables and time series |
| 5 | Jupyter (2016) | Interactive, reproducible notebooks |
| 6 | Attention Is All You Need (2017) | The Transformer architecture |
| 7 | **PyTorch 2 (2024)** | **How models like the Transformer are compiled to run fast** |

**Natural next papers:** the original PyTorch paper (2019: eager-mode design), the Hugging Face Transformers library paper (using pretrained models), and Ray (distributed execution).

---

*Notes prepared from "PyTorch 2: Faster Machine Learning Through Dynamic Python Bytecode Transformation and Graph Compilation" (Ansel et al., ASPLOS '24). Numbers and tables are from the paper; analogies and the code in Section 11 are my own additions for understanding.*
