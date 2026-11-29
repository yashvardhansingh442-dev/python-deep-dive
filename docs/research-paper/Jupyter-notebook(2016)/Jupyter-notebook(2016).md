# Jupyter Notebooks: A Publishing Format for Reproducible Computational Workflows: Detailed Notes

**Authors:** Thomas Kluyver, Benjamin Ragan-Kelley, Fernando Pérez, Brian Granger, Matthias Bussonnier, Jonathan Frederic, Kyle Kelley, Jessica Hamrick, Jason Grout, Sylvain Corlay, Paul Ivanov, Damián Avila, Safia Abdalla, Carol Willing and the Jupyter Development Team
**Published in:** *Positioning and Power in Academic Publishing: Players, Agents and Agendas* (eds F. Loizides and B. Schmidt), IOS Press, 2016, pp. 87-90
**DOI:** 10.3233/978-1-61499-649-1-87
**License:** Creative Commons Attribution (open access)
**Keywords:** notebook, reproducibility, research code

**Where it fits in your reading list:** In the NumPy 2020 review, Jupyter appeared as the interactive environment (reference 21). **This is that paper.** It is short (4 pages), so it is the quickest of your set.

| Paper | Role |
|---|---|
| NumPy (2011, 2020) | Arrays |
| SciPy 1.0 (2020) | Algorithms |
| pandas (2010) | Labelled tables |
| **Jupyter (this paper, 2016)** | **The notebook format and tools for sharing reproducible code** |

---

## 0. One-Paragraph Summary

Researchers in every field now write code, but that code often goes **unpublished**, which makes results hard to reproduce. **Jupyter notebooks** are documents that combine **prose, code and results** in one place that is both **readable and executable**. The paper explains what notebooks are (cells, kernels, a web interface, a JSON file format), the **tools for sharing them** (nbconvert, nbviewer, Binder, noWorkflow), and how notebooks are used in **academic publishing** (LIGO, supporting material, books, course materials), including the challenges that remain (citations, real-time collaboration).

---

## 1. Page 1: Abstract and Introduction

### 1.1 The abstract in plain words
- It is **increasingly necessary for researchers in all fields to write code**.
- To **reproduce** research results, that **code must be published**.
- Jupyter notebooks are "a document format for publishing code, results and explanations in a form that is **both readable and executable**."
- The paper discusses **tools and use cases**.

### 1.2 The problem the paper starts from
Researchers write code to **collect and process data, run statistical tests, run simulations and draw figures**.

- **General-purpose tools** are usually open source: NumPy, Julia, FEniCS, and so on.
- But the **specific code written for one piece of work** is often **left unpublished**, which **hinders reproducibility**.

### 1.3 Why existing ways of sharing are not good enough

| Common approach | Problem |
|---|---|
| **Describe methods in prose** | "Human language **lacks the precision of code**"; reproducing is slower and less reliable than it should be |
| **Code as separate supplementary material** | Hard for readers to **cross-reference** code and prose; risk that the two **become inconsistent** as the author keeps working on them |

### 1.4 The proposed answer
> **Notebooks**, documents integrating **prose, code and results**, "offer a way to publish a computational method which can be **readily read and replicated**."

---

## 2. Page 2: Notebooks (What They Are)

### 2.1 Design goal
Notebooks support the **whole workflow of scientific computing**, "from **interactive exploration** to **publishing a detailed record** of computation."

### 2.2 Cells
- Code is organized into **cells**: chunks that can be **individually modified and run**.
- The **output of each cell appears directly below it** and is **stored as part of the document**. (That saved output is what lets readers see results without re-running anything.)

### 2.3 Evolution of the REPL
- A notebook is an evolution of the **interactive shell / REPL** (read-evaluate-print loop), which has long been the basis of interactive programming (Iverson 1962; Spence 1975, the APL references).
- **Difference:** shells usually output **only text**. Notebooks can show **rich output**:
  - **plots**
  - **formatted mathematical equations**
  - even **interactive controls and graphics**
- **Prose can be interleaved** with code and output, to explain and highlight parts. The result is a "**computational narrative**."

### 2.4 History of the notebook idea
- The notebook interface first became popular among **mathematicians**.
- **Mathematica** and **Maple** (proprietary computer algebra systems) have notebook interfaces, and so does the open-source **SageMath**.
- **Jupyter aims to bring notebooks to a broader audience.**

### 2.5 Jupyter's key features

| Feature | Detail |
|---|---|
| **Open source** | Free to use and modify |
| **Language-independent** | Works with many languages through **kernels** |
| **Kernels** | Language backends that talk to Jupyter through **one common, documented protocol**. **Over 50** existed already, "from **C++ to Bash**" |
| **Origin** | Grew out of **IPython** (Pérez and Granger, 2007), which first offered this interface **only for Python** |
| **Python kernel** | IPython still provides the **canonical Python kernel** |
| **Web-based** | Accessed through a **modern web browser** |
| **File format** | Simple, documented **JSON** with the extension **`.ipynb`** |

### 2.6 Why the browser interface matters
- The same interface works **locally (like a desktop app)** or on a **remote server**.
- On a remote server, the user only needs **a web browser**. Example: a **teacher** sets up the software on a server and students get easy access (no installs on each student's computer).

### 2.7 Why a documented JSON format matters
It is "simple to write **other software tools** which access and manipulate these files." This is what allowed an ecosystem (converters, viewers, linters, diff tools) to grow around notebooks.

---

## 3. Pages 2-3: Sharing and Reproducibility

Notebooks "record a computation in order to **explain it in detail to others**," and a set of tools makes sharing easy.

### 3.1 nbconvert (convert notebooks to other formats)
- Part of the Jupyter project.
- Converts `.ipynb` files to **HTML, LaTeX and PDF** (and more), so people can read them **without any Jupyter software installed**.
- Uses the **Jinja** templating engine, so the conversion "can be **completely customised**" for different outputs.

### 3.2 nbviewer (a hosted web service built on nbconvert)
- Gives an **HTML view of any notebook file published anywhere on the web**.
- The main instance is at nbviewer.jupyter.org, but since it's open source, **anyone can run their own**, for example on an **internal network** for notebooks that **should not be public**.
- **Big advantage over publishing plain converted HTML:** nbviewer pages **link back to the notebook file**, so interested readers can **download, run and modify it** themselves.

### 3.3 Binder (live, runnable notebooks)
- nbconvert and nbviewer share **static** (rendered) notebooks. **Binder** shares **live** ones, **including a computational environment** where the code can be run.
- **How it works:**
  1. The author publishes the notebooks on **GitHub** along with an **environment specification** (in one of a few common formats).
  2. The author points the Binder web service at the repository.
  3. Binder automatically creates a **temporary environment** with the notebooks and the **libraries and data** needed to run them.
- Result: code published in an **interactive, immediately verifiable** form.

### 3.4 What the tools preserve together

| What is preserved | By what |
|---|---|
| The **scientific code** | Notebook file in a git repository |
| The **computational environment** | Environment specification used by Binder |
| The **data** | Stored in the git repo, so only **within its size limits** |

### 3.5 Provenance tracking: noWorkflow
- **Third-party tool** that works with this setup to track **provenance**: how **inputs, code and generated files relate**.
- It captures the execution of a **marked notebook cell**, or of a **script run through its command-line tool**, as a "**trial**."
- A trial records, in a **database**: the **code used**, the **environment** it ran in, the **versions of modules** used, and the **files read and written**.

---

## 4. Pages 3-4: Notebooks in Academic Publishing

### 4.1 Papers with supporting notebooks
- Several papers are published **with notebooks that reproduce the analysis or key plots**.
- **Headline example: LIGO's detection of gravitational waves** (announced in 2016).
  - The team posted a notebook showing in detail **how to filter and process the data** to reveal the signature of a **distant black hole merger**.
  - Others quickly made it available through **Binder** (the `minrk/ligo-binder` repository), so **anyone could replicate the analysis without downloading or installing anything**.
- Other fields using supporting notebooks: **geology, genetics, computer science** (for example Sylvester et al. 2013, Olson and Roberts 2015, Brown et al. 2012).

### 4.2 Books and course materials
- Authors have written **books as collections of IPython notebooks**. Some were **printed**: Unpingco (2014, *Python for Signal Processing*), Davidson-Pilon (2015, *Bayesian Methods for Hackers*), Rossant (2014, *IPython Interactive Computing and Visualization Cookbook*).
- Others are **published only online**. **Course materials** are a notable group, used to **accompany teaching** and for **self-study**: Caporaso (applied bioinformatics), Barba (*12 Steps to Navier-Stokes*, CFD Python), Johansson (QuTiP lectures).

### 4.3 Can whole papers be written as notebooks? (Not yet)
- "It is **not yet very practical** to write academic papers themselves as notebooks, but we are working towards this."
- **The tricky point: citations.** They need **structured source data** formatted very precisely, often **depending on the journal**.
- **Experimental solution: `cite2c`** (by author Thomas Kluyver):
  - Search your reference library stored in **Zotero**.
  - Insert citations into a **Markdown cell**.
  - Citations and bibliography are rendered by **citeproc-js** using the **Citation Style Language (CSL)** format.

### 4.4 New publishing paradigms
- Notebooks suit **post-publication review**.
- **Digital objects** such as **GitHub repositories** (which may contain notebooks) and **blog posts** (which may be made from notebooks) can now be **archived and given permanent DOIs** (via GitHub and Zenodo-style archiving), so they can be **cited** in other publications.
- Jupyter is part of the coalition around **Hypothes.is**, an open-source tool for **annotating documents on the web**.

### 4.5 Real-time collaboration
- Work was under way to let **multiple authors edit one notebook together**, with changes **instantly visible to all**.
- Goal: reduce the chance of **two people changing the same thing in different ways**.

---

## 5. Page 4: References Worth Knowing

| Reference | Why it matters |
|---|---|
| Pérez and Granger (2007). *IPython: A System for Interactive Scientific Computing.* CiSE 9(3) | The origin of Jupyter |
| LIGO Scientific Collaboration et al. (2016). *Observation of Gravitational Waves from a Binary Black Hole Merger.* PRL 116 | The big example; a LIGO tutorial notebook accompanied it |
| Perkel (2015). *Annotating the Scholarly Web.* Nature 528 | Hypothes.is |
| Iverson (1962). *A Programming Language* | APL: early interactive programming and the REPL tradition |
| Books: Unpingco, Davidson-Pilon, Rossant | Books built from notebooks |

---

## 6. Modern Update (What Changed Since 2016)

The paper is from 2016. Some things in it have evolved, so here are cautious pointers (check the current Jupyter docs for details):

| In the paper (2016) | Today |
|---|---|
| "Jupyter Notebook" (classic web interface) | Still available; **JupyterLab** is the newer, more flexible interface (multiple panels, file browser, terminals, extensions) |
| "Over 50 kernels" | The kernel list has grown a lot; Python, R, Julia and many others |
| nbconvert, nbviewer, Binder | All still exist (Binder runs at mybinder.org); GitHub and other platforms also render `.ipynb` files directly |
| "Real-time collaboration is under way" | Real-time collaboration is now available through Jupyter extensions |
| "Papers can't easily be notebooks" | **Jupyter Book** and similar tools turn notebooks into books and websites; the citation problem is still partly open |
| Environment specs "in one of a few formats" for Binder | Common ones include `requirements.txt`, `environment.yml` and `Dockerfile` in the repo |

---

## 7. Quick Revision Sheet

### Key terms

| Term | Meaning |
|---|---|
| **Notebook** | A document combining prose, code and results |
| **Cell** | A chunk of code or text that can be edited and run on its own |
| **REPL** | Read-evaluate-print loop (an interactive shell) |
| **Rich output** | Plots, equations, interactive controls, not just text |
| **Computational narrative** | Prose interleaved with code and output to tell the story of an analysis |
| **Kernel** | The language backend that runs the code and talks to Jupyter |
| **IPython** | The project Jupyter grew from; provides the canonical Python kernel |
| **`.ipynb`** | The notebook file format (documented JSON) |
| **nbconvert** | Converts notebooks to HTML, LaTeX, PDF and more |
| **Jinja** | Templating engine used by nbconvert for customization |
| **nbviewer** | Web service that renders notebooks from any URL as HTML, with a link to the file |
| **Binder** | Builds a temporary live environment from a GitHub repo so notebooks can be run in the browser |
| **Provenance** | The history of how inputs, code and outputs relate |
| **noWorkflow** | Tool that records code, environment, module versions and files for each run ("trial") |
| **cite2c** | Experimental plugin for inserting Zotero citations into Markdown cells |
| **CSL / citeproc-js** | Citation Style Language and the JavaScript renderer |
| **Hypothes.is** | Open-source web annotation tool |

### Key facts

| Fact | Value |
|---|---|
| File extension | `.ipynb` (JSON) |
| Kernels at the time | Over 50 (C++ to Bash) |
| Notebook interface first popular with | Mathematicians (Mathematica, Maple, SageMath) |
| Jupyter grew out of | IPython (2007) |
| Key example | LIGO gravitational-wave notebook plus Binder |
| Open problem named | Citations in notebooks; real-time collaboration |

### Five big ideas of the paper
1. Unpublished research code **blocks reproducibility**; prose alone is not precise enough, and separate supplementary code gets out of sync.
2. A **notebook** puts **prose, code and results together**, with output stored in the document.
3. **Kernels** make Jupyter **language-independent**; the **browser interface** makes it easy to run locally or on a server.
4. **nbconvert, nbviewer and Binder** let you share **static** and **live** versions; **noWorkflow** adds **provenance**.
5. Notebooks already support **papers, books and courses** (LIGO is the flagship example), with **citations** and **collaboration** still being worked on.

---

## 8. Self-Test Questions

1. Why does the paper say describing methods only in prose is not enough?
2. What problem arises when code is published separately as supplementary material?
3. What is a cell, and where does a cell's output appear?
4. How do notebooks improve on the traditional REPL?
5. What is a kernel, and why does it make Jupyter language-independent?
6. What is the relationship between IPython and Jupyter?
7. What format are notebook files in, and why does that matter?
8. What does nbconvert do, and what role does Jinja play?
9. What advantage does nbviewer have over just publishing converted HTML?
10. What does Binder add that nbviewer does not?
11. What three things does the nbconvert + nbviewer + Binder + git combination preserve?
12. What does noWorkflow record in a "trial"?
13. Describe the LIGO example.
14. Why is it hard to write a full academic paper as a notebook, and what is cite2c's approach?
15. What two future directions does the paper mention at the end?

<details>
<summary>Answers</summary>

1. Human language lacks the precision of code, so reproducing methods is slower and less reliable.
2. Readers find it hard to cross-reference code and prose, and the two can become inconsistent as the author works.
3. A cell is a chunk of code that can be individually modified and run; its output appears directly below it and is stored in the document.
4. Notebooks can show rich output (plots, equations, interactive controls) instead of only text, and can interleave prose to form a computational narrative.
5. A kernel is a language backend that communicates with Jupyter through a common documented protocol, so any language with a kernel can be used (over 50 existed).
6. Jupyter grew out of IPython, which first offered the notebook interface only for Python; IPython still provides the canonical Python kernel.
7. A simple, documented JSON format (`.ipynb`); other tools can easily read and manipulate it.
8. It converts notebooks to HTML, LaTeX, PDF and more so they can be read without Jupyter; Jinja templating lets the output be fully customized.
9. nbviewer's HTML links back to the notebook file, so readers can download, run and modify it.
10. Binder builds a live, temporary computing environment (with libraries and data) so readers can run the notebook, not just view it.
11. The code, the computational environment, and the data (within git repository size limits).
12. The code used, the environment, versions of modules used, and the files read and written.
13. LIGO posted a notebook showing how to filter and process data to reveal the black hole merger signal; others made it available through Binder so anyone could replicate it without installing anything.
14. Citations require precisely formatted structured source data that can vary by journal; cite2c lets you search a Zotero library and insert citations into Markdown cells, rendered with citeproc-js using CSL.
15. Real-time collaboration on notebooks and further work toward writing papers as notebooks (also post-publication review and annotation tools like Hypothes.is).

</details>

---

## 9. Hands-On Practice (Modern Commands and Code)

### 9.1 Install and start
```bash
pip install jupyterlab           # includes the classic notebook interface components
jupyter lab                      # or: jupyter notebook
```

### 9.2 Look inside an `.ipynb` file (it's just JSON)
```python
import json, nbformat
from nbformat.v4 import new_notebook, new_markdown_cell, new_code_cell

# Build a tiny notebook programmatically
nb = new_notebook()
nb.cells = [
    new_markdown_cell("# My analysis\nThis notebook mixes **prose**, code and results."),
    new_code_cell("import numpy as np\nx = np.arange(5)\nx ** 2"),
]
nbformat.write(nb, "demo.ipynb")

# Read it back as plain JSON
with open("demo.ipynb") as f:
    raw = json.load(f)
print(raw.keys())                         # cells, metadata, nbformat, nbformat_minor
print(raw["cells"][1]["cell_type"])       # 'code'
```

### 9.3 Convert with nbconvert
```bash
jupyter nbconvert --to html demo.ipynb                      # HTML
jupyter nbconvert --to latex demo.ipynb                     # LaTeX
jupyter nbconvert --to pdf demo.ipynb                       # PDF (needs a LaTeX installation)
jupyter nbconvert --to html --execute demo.ipynb            # run all cells first, then convert
jupyter nbconvert --to notebook --execute demo.ipynb        # re-execute and save a fresh copy
```

### 9.4 Make a repo Binder-ready
1. Put your notebook(s) in a GitHub repository.
2. Add an environment file, for example `requirements.txt`:
   ```
   numpy
   matplotlib
   pandas
   ```
   (or an `environment.yml` for conda).
3. Go to mybinder.org, paste the repository URL and launch. Anyone with the link gets a live copy in the browser.

### 9.5 Good notebook habits for reproducibility (from the paper's ideas)
- Write **prose between cells** so the narrative explains the code.
- **Restart the kernel and run all cells** from top to bottom before sharing, to confirm the notebook runs in order.
- List **library versions** (`pip freeze` or `environment.yml`) so the environment can be rebuilt.
- Keep **small data** in the repo (or point to where it can be downloaded).
- Add a **README** that explains how to run it (and a Binder badge if you use Binder).

---

## 10. Reading Order for the Five Papers

| Order | Paper | You learn |
|---|---|---|
| 1 | NumPy array (2011) | How arrays work in memory |
| 2 | Array programming with NumPy (2020) | NumPy's role and the array-protocol ecosystem |
| 3 | SciPy 1.0 (2020) | The algorithm layer and project organization |
| 4 | pandas (2010) | Labelled tables and time series |
| 5 | **Jupyter (2016)** | **The interactive environment and how to share reproducible work** |

---

*Notes prepared from "Jupyter Notebooks: a publishing format for reproducible computational workflows" (Kluyver et al., in Loizides and Schmidt (eds), Positioning and Power in Academic Publishing, IOS Press, 2016, pp. 87-90), licensed under CC BY. Section 6 and Section 9 are additions for orientation and are not claims from the paper.*
