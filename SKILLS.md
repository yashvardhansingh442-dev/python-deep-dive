# Skills

A living record of what I can do in Python today, what I am still learning, and where the proof is in this repo. Every skill links to the file that shows it. If a skill has no link, it does not belong on this page yet.

> **Self-assessed.** Levels are my own honest judgement, not a certification. The evidence links are there so you can judge for yourself.

---

## How to read this page

| Level | Meaning |
|---|---|
| 🟢 **Working** | I use it without looking things up, and the repo has code or notes that show it |
| 🟡 **Learning** | I understand the idea and have examples, but I still make mistakes or need references |
| ⚪ **Planned** | On the roadmap, not started yet. No claim is made |

Last reviewed: **November 2026**

---

## Summary

| Area | Level | Evidence |
|---|---|---|
| [Python fundamentals](#1-python-fundamentals) | 🟢 Working | [`curriculum/`](curriculum/) |
| [Data structures](#2-data-structures) | 🟢 Working | [`curriculum/`](curriculum/) |
| [Functions and scope](#3-functions-and-scope) | 🟢 Working | [`functions.md`](curriculum/functions.md) |
| [Error handling and files](#4-error-handling-and-files) | 🟢 Working | [`exception_handling.md`](curriculum/exception_handling.md) |
| [Object-oriented basics](#5-object-oriented-basics) | 🟡 Learning | [`OOPs-basic.md`](curriculum/OOPs-basic.md) |
| [NumPy](#6-numpy) | 🟢 Working | [`learning-codes/library/numpy/`](learning-codes/library/numpy/) |
| [Linear algebra with code](#7-linear-algebra-with-code) | 🟡 Learning | [`learning-codes/linalg/`](learning-codes/linalg/) |
| [SciPy](#8-scipy) | 🟡 Learning | [`learning-codes/library/scipy/`](learning-codes/library/scipy/), [`curriculum/scipy/`](curriculum/scipy/) |
| [Plotting and data (Matplotlib, pandas)](#9-plotting-and-data-matplotlib-pandas) | 🟡 Learning | [`library/matplotlib/`](learning-codes/library/matplotlib/), [`library/pandas/`](learning-codes/library/pandas/) |
| [Building a program](#10-building-a-program) | 🟡 Learning | [`SpendSense.py`](projects/numpy/SpendSense.py) |
| [Tooling and quality](#11-tooling-and-quality) | 🟡 Learning | [`ci.yml`](.github/workflows/ci.yml), [`Makefile`](Makefile) |
| [Git and GitHub](#12-git-and-github) | 🟢 Working | [commit history](https://github.com/yashvardhansingh442-dev/python-deep-dive/commits/main) |
| [Testing](#13-testing) | 🟡 Learning | [`test_inputs.py`](tests/test_inputs.py) |
| [Advanced Python](#14-advanced-python) | ⚪ Planned | see [roadmap](README.md#9-roadmap) |

---

## 1. Python fundamentals

🟢 **Working**

| Skill | What I can do | Evidence |
|---|---|---|
| Variables and naming | Create and reassign variables, explain that a name points to a value, follow naming rules | [`variable.md`](curriculum/variable.md), [`var.py`](learning-codes/python/variable/var.py) |
| Data types | Use `int`, `float`, `str`, `bool`, check types with `type()` | [`datatypes.md`](curriculum/datatypes.md), [`datatype_check.py`](learning-codes/python/datatype/datatype_check.py) |
| Type casting | Convert between types, and know that implicit and explicit casting differ | [`typecasting.py`](learning-codes/python/basics/typecasting.py) |
| Operators | Arithmetic, comparison, logical and assignment operators; identity versus equality; operator precedence | [`operator.md`](curriculum/operator.md) |
| User input and output | Read with `input()`, format with f-strings | [`inp-user.py`](learning-codes/python/basics/inp-user.py), [`f-string.py`](learning-codes/python/string/f-string.py), [`rectangle_area.py`](learning-codes/python/rectangle_area.py) |
| Conditionals | `if` / `elif` / `else`, nested conditions, truthy and falsy values, ternary expressions | [`conditionals.md`](curriculum/conditionals.md) |
| Loops | `for`, `while`, `break`, `continue`, loop `else`, nested loops | [`loops.md`](curriculum/loops.md) |

---

## 2. Data structures

🟢 **Working**

| Skill | What I can do | Evidence |
|---|---|---|
| Strings | Indexing, slicing, immutability, common methods, formatting | [`strings.md`](curriculum/strings.md) |
| Lists | Mutate in place, slice, use methods, copy safely, build lists with comprehensions | [`list.md`](curriculum/list.md), [`loops.md`](curriculum/loops.md) |
| Tuples | Use them as immutable sequences, unpack them | [`tuples.md`](curriculum/tuples.md) |
| Sets | Remove duplicates, test membership, use set operations | [`sets.md`](curriculum/sets.md) |
| Dictionaries | Add, update, remove, nest, merge, use dictionary comprehensions | [`dictionaries.md`](curriculum/dictionaries.md) |
| Choosing the right one | Explain when to use a list, tuple, set or dictionary and why | the notes above |

---

## 3. Functions and scope

🟢 **Working**

| Skill | What I can do | Evidence |
|---|---|---|
| Defining functions | Parameters, return values, default and keyword arguments | [`functions.md`](curriculum/functions.md) |
| Flexible arguments | `*args` and `**kwargs`, and combining argument types | [`functions.md`](curriculum/functions.md) |
| Scope | Explain the LEGB rule, use `global` and `nonlocal` | [`function-scope-closures-legb-rules.md`](curriculum/function-scope-closures-legb-rules.md) |
| Closures | Build a closure-based counter | same note |
| Input validation | Write small helpers that keep asking until the input is valid | [`SpendSense.py`](projects/numpy/SpendSense.py), [`inputs.py`](src/pydeep/inputs.py) (`read_days`, `read_numbers`, `read_income`) |

---

## 4. Error handling and files

🟢 **Working**

| Skill | What I can do | Evidence |
|---|---|---|
| Exceptions | `try` / `except` / `else` / `finally`, catching specific exceptions, reading the exception object | [`exception_handling.md`](curriculum/exception_handling.md) |
| Raising errors | Raise built-in exceptions and define custom ones | same note |
| File I/O | Open files with `with`, read and write text, handle missing files safely | [`files_io.md`](curriculum/files_io.md) |
| Defensive input | Reject bad values (non-numbers, negatives, wrong counts, `nan` and `inf`) instead of crashing | [`inputs.py`](src/pydeep/inputs.py), [`shoppin-cart.py`](learning-codes/python/shoppin-cart.py) |

---

## 5. Object-oriented basics

🟡 **Learning**

| Skill | What I can do | Evidence |
|---|---|---|
| Classes and objects | Define classes, `__init__`, instance methods | [`OOPs-basic.md`](curriculum/OOPs-basic.md) |
| Attributes | Tell class attributes from instance attributes | same note |
| Inheritance and encapsulation | Basic inheritance with `super()`, convention-based privacy | same note |
| Dunder methods | Implement `__eq__`, `__repr__` and `__str__`, and explain `==` versus `is` | [`__eq__.py`](learning-codes/python/basics/__eq__.py), [`OOPs-basic.md`](curriculum/OOPs-basic.md) |

**Still to learn:** properties, `__slots__`, abstract base classes, dataclasses, composition versus inheritance.

---

## 6. NumPy

🟢 **Working**

| Skill | What I can do | Evidence |
|---|---|---|
| Creating arrays | 0-D, 1-D and multi-dimensional arrays, `ndim` and `shape` | [`zero-dim-arr.py`](learning-codes/library/numpy/zero-dim-arr.py), [`single-dim-arr.py`](learning-codes/library/numpy/single-dim-arr.py), [`multi-dim-arr.py`](learning-codes/library/numpy/multi-dim-arr.py) |
| Indexing and slicing | Index across several dimensions, slice with steps, reverse | [`slicing.py`](learning-codes/library/numpy/slicing.py), [`multi-dim-indexing.py`](learning-codes/library/numpy/multi-dim-indexing.py) |
| Vectorized math | Scalar and element-wise arithmetic, math functions without loops | [`arithmetic-scalar.py`](learning-codes/library/numpy/arithmetic-scalar.py), [`element-wise-arthimetic.py`](learning-codes/library/numpy/element-wise-arthimetic.py), [`arithmetic-vector.py`](learning-codes/library/numpy/arithmetic-vector.py) |
| Aggregation | Sum, mean, standard deviation, variance, min, max, argmin, argmax, along an axis | [`aggregate-function.py`](learning-codes/library/numpy/aggregate-function.py) |
| Broadcasting | Explain the shape rules and use them on `(1, n)` and `(n, 1)` arrays | [`broadcasting.py`](learning-codes/library/numpy/broadcasting.py) |
| Filtering | Boolean masks, comparison operators, `np.where` | [`filtering.py`](learning-codes/library/numpy/filtering.py), [`comp-operator.py`](learning-codes/library/numpy/comp-operator.py) |
| Random numbers | Seeded generators, random integers, floats and uniform values | [`rand-num.py`](learning-codes/library/numpy/rand-num.py), [`uniform_rng.py`](learning-codes/library/numpy/uniform_rng.py) |
| Reference and practice | Wrote a full NumPy guide and worked through a tutorial and workbook; the 100 exercises are partly done | [`NumPy.md`](curriculum/numpy/NumPy.md), [`Numpy-tutorial.ipynb`](learning-codes/library/numpy/Numpy-tutorial.ipynb), [`Numpy-workbook.ipynb`](learning-codes/library/numpy/Numpy-workbook.ipynb), [`100_Numpy_exercises.ipynb`](learning-codes/library/numpy/100_Numpy_exercises.ipynb) |

**Still to learn:** structured arrays, `np.einsum`, memory layout and views versus copies, performance profiling.

---

## 7. Linear algebra with code

🟡 **Learning**

| Skill | What I can do | Evidence |
|---|---|---|
| Vectors and matrices | Create and add vectors, build matrices | [`vectoradd.py`](learning-codes/linalg/vectoradd.py), [`firstmatrix.py`](learning-codes/linalg/firstmatrix.py), [`raw.py`](learning-codes/linalg/raw.py) |
| Solving systems | Solve small systems with elimination and with `np.linalg.solve`, and compare the answers | [`elimination.py`](learning-codes/linalg/elimination.py), [`elimination_method.py`](learning-codes/linalg/elimination_method.py), [`numpy_and_det.py`](learning-codes/linalg/numpy_and_det.py) |
| Classifying systems | Tell whether a system has one, none or infinitely many solutions | [`elimination.py`](learning-codes/linalg/elimination.py) |
| Visualizing equations | Plot a line and mark its intercepts with Matplotlib | [`equation.py`](learning-codes/linalg/equation.py) |
| Cost of algorithms | Measure how recursive determinants blow up compared with `np.linalg.solve`, and count elimination steps | [`det-exp.py`](learning-codes/linalg/det-exp.py), [`Counting_steps.py`](learning-codes/linalg/Counting_steps.py) |

**Still to learn:** my own code experiments for eigenvalues, decompositions (LU, QR, SVD, Cholesky) and numerical stability. The SciPy notes in [Module 2](curriculum/scipy/Module%2002%20-%20Linear-algebra/) explain these topics, but `learning-codes/linalg/` does not yet have experiments that prove them, so no claim is made.

---

## 8. SciPy

🟡 **Learning**

| Skill | What I can do | Evidence |
|---|---|---|
| Importing SciPy | Import submodules, alias them, and import a single function | [`how-to-import.ipynb`](learning-codes/library/scipy/how-to-import.ipynb) |
| Optimization basics | Minimize a function with `minimize` and `minimize_scalar` | [`how-to-import.ipynb`](learning-codes/library/scipy/how-to-import.ipynb) |
| Sparse matrices | Build a sparse matrix from coordinates with `csr_array` | [`main.ipynb`](learning-codes/library/scipy/main.ipynb) |
| NumPy foundations for SciPy | Revise arrays, indexing, broadcasting and `np.linalg.solve` before using SciPy | [`Numpy-refresher.ipynb`](learning-codes/library/scipy/Numpy-refresher.ipynb) |

**Study material, not a skill claim:** I have written SciPy course notes for [Foundations](curriculum/scipy/Module%2000%20-%20Foundations.md), [Special functions](curriculum/scipy/Module%2001%20-%20Special%20-functions.md) and [Linear algebra](curriculum/scipy/Module%2002%20-%20Linear-algebra/Solving-and-measuring.md) (three phases). Each skill above moves up only when there is code in the repo that uses it.

**Still to learn:** statistics, interpolation, integration, and the code experiments that go with the linear algebra notes.

---

## 9. Plotting and data (Matplotlib, pandas)

🟡 **Learning**

| Skill | What I can do | Evidence |
|---|---|---|
| Basic charts | Line, bar, pie, scatter and histogram plots | [`basic.py`](learning-codes/library/matplotlib/basic.py), [`bar-charts.py`](learning-codes/library/matplotlib/bar-charts.py), [`pie-charts.py`](learning-codes/library/matplotlib/pie-charts.py), [`scatter-plot.py`](learning-codes/library/matplotlib/scatter-plot.py), [`histograms.py`](learning-codes/library/matplotlib/histograms.py) |
| Plot styling | Titles, labels, grid lines and subplots | [`labels-title.py`](learning-codes/library/matplotlib/labels-title.py), [`grid-lines.py`](learning-codes/library/matplotlib/grid-lines.py), [`subplots.py`](learning-codes/library/matplotlib/subplots.py) |
| Figure and axes model | Explain the difference and use the object-oriented `fig, ax` style | [`Plotting-matplotlib.ipynb`](learning-codes/library/matplotlib/Plotting-matplotlib.ipynb) |
| pandas basics | Create a Series with labels, use `.loc`, build a DataFrame from a dictionary, filter rows | [`basicpd.py`](learning-codes/library/pandas/basicpd.py), [`dict-pd.py`](learning-codes/library/pandas/dict-pd.py), [`filteringpd.py`](learning-codes/library/pandas/filteringpd.py) |

**Still to learn:** pandas beyond the basics (reading files, grouping, merging, cleaning), and using either library inside a project.

---

## 10. Building a program

🟡 **Learning**

| Skill | What I can do | Evidence |
|---|---|---|
| Structuring a script | Split a program into small functions with docstrings | [`SpendSense.py`](projects/numpy/SpendSense.py) |
| Combining inputs into arrays | Turn several validated inputs into a `(days, categories)` NumPy array with `np.column_stack` | same file |
| Planning in small steps | Build the input layer first, then the report | [README roadmap](README.md#9-roadmap) |
| Entry point | Use `main()` and `if __name__ == "__main__":` | same file |
| Separating logic from I/O | Input helpers take `input_fn`/`output_fn`, so they can be tested | [`inputs.py`](src/pydeep/inputs.py) |

**Still to learn:** command-line arguments, packaging a small tool, finishing a project end to end (SpendSense still has no report).

---

## 11. Tooling and quality

🟡 **Learning**

| Skill | What I can do | Evidence |
|---|---|---|
| Project layout | `src/` layout, `pyproject.toml`, optional dependency groups | [`pyproject.toml`](pyproject.toml), [`src/pydeep/`](src/pydeep/) |
| Linting and formatting | Configure and run `ruff`; the older study scripts and notebooks still have warnings to clean up | [`pyproject.toml`](pyproject.toml) |
| Type checking | Run `mypy --strict` on a package | [`Makefile`](Makefile) |
| Automation | Write a GitHub Actions workflow with a Python version matrix | [`ci.yml`](.github/workflows/ci.yml) |
| Task running | Wrap common commands in a `Makefile` | [`Makefile`](Makefile) |
| Virtual environments | Create and use a `.venv` | [`Makefile`](Makefile) |

**Still to learn:** running coverage and format checks in CI, pre-commit hooks, building and publishing a package.

---

## 12. Git and GitHub

🟢 **Working**

| Skill | What I can do | Evidence |
|---|---|---|
| Daily workflow | Commit in small steps with clear messages and push to GitHub | [commit history](https://github.com/yashvardhansingh442-dev/python-deep-dive/commits/main) |
| Repository hygiene | Maintain a `.gitignore`, a license, and a readable README | [`.gitignore`](.gitignore), [`LICENSE`](LICENSE), [`README.md`](README.md) |
| Line endings | Keep them consistent with `.gitattributes` | [`.gitattributes`](.gitattributes) |

---

## 13. Testing

🟡 **Learning**

| Skill | What I can do | Evidence |
|---|---|---|
| Writing tests | Write `pytest` tests with plain `assert` and descriptive names | [`test_inputs.py`](tests/test_inputs.py), [`test_package.py`](tests/test_package.py) |
| Parametrized tests | Run one test over many bad inputs with `@pytest.mark.parametrize` | [`test_inputs.py`](tests/test_inputs.py) |
| Testing code that reads input | Replace `input()` and `print()` with scripted fakes, so no keyboard is needed | [`test_inputs.py`](tests/test_inputs.py) (`scripted`, `run`) |
| Edge cases | Cover tricky inputs such as `"²"`, `nan` and `inf` | [`test_inputs.py`](tests/test_inputs.py) |

The suite has 22 tests, all for `pydeep.inputs`, plus a version smoke test.

**Still to learn:** fixtures, testing files and exceptions, mocking, measuring coverage in CI, testing numerical code.

---

## 14. Advanced Python

⚪ **Planned**

No claims yet. These are the topics I intend to study and then write up with experiments:

- Decorators and descriptors
- Generators and iterators
- The Python data model and memory (references, mutability, `id`, the garbage collector)
- Reading bytecode with `dis`
- Concurrency: threads, processes, the GIL, `asyncio`
- Profiling and performance (`cProfile`, `timeit`)
- Type hints in depth (generics, protocols)
- Web frameworks: [`learning-codes/framework/Django/`](learning-codes/framework/Django/) holds only the generated starter project, so I make no claim here yet

---

## Current focus

1. Finish SpendSense: summary report, then use the income value it already collects.
2. Move reusable pieces into `src/pydeep/` with real tests, including fixtures.
3. Clean up the lint warnings in `learning-codes/` and add coverage and format checks to CI.
4. Start the debugging casebook: small broken examples, the cause and the fix.

---

## How this page is kept honest

- A skill is only listed if a file in this repo shows it.
- A skill moves from 🟡 to 🟢 only when I have used it in a project, not just in an example.
- Course notes I have written are study material. They do not count as a skill until code in the repo uses the idea.
- When I find I was wrong about something, I change the level and say why.
- Corrections are welcome: open an issue if a claim here does not match the evidence.
