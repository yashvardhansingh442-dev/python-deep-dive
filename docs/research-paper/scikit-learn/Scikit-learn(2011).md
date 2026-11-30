# Scikit-learn: Machine Learning in Python: Detailed Notes

**Authors:** Fabian Pedregosa, Gaël Varoquaux, Alexandre Gramfort, Vincent Michel, Bertrand Thirion, Olivier Grisel, Mathieu Blondel, Peter Prettenhofer, Ron Weiss, Vincent Dubourg, Jake Vanderplas, Alexandre Passos, David Cournapeau, Matthieu Brucher, Matthieu Perrot, Édouard Duchesnay
**Published in:** *Journal of Machine Learning Research (JMLR)* 12 (2011), pp. 2825-2830 (submitted 3/11, revised 8/11, published 10/11). Editor: Mikio Braun.
**Original website:** scikit-learn.sourceforge.net (the project now lives at scikit-learn.org and on GitHub)

**Where it fits in your reading list:** This is item 7 from my first list. It is a **short software paper (6 pages)**. It was cited in the NumPy review as the library built on NumPy for machine learning, and in the SciPy paper as the library that covers ML while SciPy covers the building blocks. The Transformer and PyTorch 2 papers are about deep learning. This one is about **classical machine learning** (SVMs, k-means, PCA, Lasso and so on) and, most importantly, about **API design**.

---

## 0. One-Paragraph Summary

scikit-learn is a Python library with a **wide range of state-of-the-art machine learning algorithms** for **medium-scale supervised and unsupervised problems**. It aims to make ML usable by **non-specialists**, with emphasis on **ease of use, performance, documentation and API consistency**. Its design is simple: every model is an **estimator** with `fit`; supervised ones add `predict`; data-transforming ones add `transform`; most have `score`. Tools like **cross-validation iterators, `GridSearchCV` and `Pipeline`** are built on the same interface so they combine freely. It is built on **NumPy, SciPy and Cython**, ships C++ libraries **LibSVM** and **LibLinear**, uses the permissive **BSD license**, and a small benchmark shows it is competitive with or faster than other Python ML toolkits.

---

## 1. Page 2: Abstract and Introduction

### 1.1 Abstract in plain words
- scikit-learn is "a Python module integrating a wide range of state-of-the-art machine learning algorithms for **medium-scale supervised and unsupervised problems**."
- It "focuses on bringing machine learning to **non-specialists** using a **general-purpose high-level language**."
- Emphasis: **ease of use, performance, documentation, API consistency**.
- **Minimal dependencies**, **simplified BSD license**: encourages use in **both academic and commercial settings**.
- Keywords: Python, supervised learning, unsupervised learning, model selection.

| Term | Simple meaning |
|---|---|
| **Supervised learning** | Learn from examples **with labels** (for example classify emails as spam or not) |
| **Unsupervised learning** | Find structure in data **without labels** (for example clustering, dimensionality reduction) |
| **Medium-scale** | Data that fits in memory on one machine (the paper lists "online learning, to scale to large data sets" as future work) |
| **Non-specialist** | Someone who is not an ML researcher: biologists, physicists, web developers |

### 1.2 Motivation
- Python is becoming a top language for scientific computing, thanks to its **high-level interactive nature** and its maturing ecosystem (references: Dubois 2007 and Millman and Aivazis 2011, the CiSE special issues).
- It is used not only in academia but also in **industry**.
- There is a **growing need for statistical data analysis by non-specialists** in the software and web industries and in fields like **biology or physics**.

### 1.3 How scikit-learn differs from other Python ML toolboxes

| # | Difference | Compared with |
|---|---|---|
| i | Distributed under the **BSD license** | Some others use GPL |
| ii | **Incorporates compiled code** for efficiency | Unlike **MDP** and **PyBrain** |
| iii | Depends **only on NumPy and SciPy**, so it is easy to distribute | Unlike **PyMVPA**, which has optional dependencies such as **R** and **Shogun** |
| iv | Focuses on **imperative programming** | Unlike **PyBrain**, which uses a **data-flow framework** |

### 1.4 Compiled libraries included
Mostly Python, but it incorporates two **C++ libraries** with compatible licenses:
- **LibSVM** (Chang and Lin, 2001): reference implementation of **support vector machines (SVMs)**.
- **LibLinear** (Fan et al., 2008): reference implementation of **linear models for large classification** (generalized linear models).

### 1.5 Distribution
- **Binary packages** for many platforms, including **Windows and any POSIX system**.
- Thanks to its liberal license it ships in **Ubuntu, Debian, Mandriva, NetBSD, Macports** and commercial distributions such as the **Enthought Python Distribution**.

---

## 2. Page 3: Project Vision

The project is guided by five principles:

| Principle | What it means in practice |
|---|---|
| **Code quality** | The goal is **"solid implementations" rather than as many features as possible.** Quality is ensured by **unit tests** (**81% test coverage** as of release **0.8**), **static analysis tools** (`pyflakes`, `pep8`), **consistent naming** of functions and parameters, strict adherence to Python coding guidelines and **NumPy-style documentation** |
| **BSD licensing** | Most of the Python ecosystem is non-copyleft (permissive), good for **commercial adoption**. The cost: some existing scientific code cannot be used, such as the **GSL** (GNU Scientific Library, a copyleft library) |
| **Bare-bone design and API** | Lower the barrier to entry: **avoid framework code** and **keep the number of different objects to a minimum**, using **NumPy arrays as data containers** |
| **Community-driven development** | Collaborative tools: **git, GitHub and public mailing lists**. External contributions are welcome and encouraged |
| **Documentation** | A **~300-page user guide** (narrative docs, class references, tutorial, installation instructions) plus **60+ examples**, some real-world. They **minimize ML jargon** while staying precise about algorithms |

*Why this matters:* These choices explain why scikit-learn became so widely used: it is **consistent, documented, tested and legally easy to adopt**. It chooses **fewer, solid** algorithms over a huge feature list.

---

## 3. Page 3: Underlying Technologies

| Technology | Role in scikit-learn |
|---|---|
| **NumPy** | The **base data structure** for data **and** model parameters. Input data is a NumPy array, so it fits with other scientific Python libraries. NumPy's **view-based memory model limits copies**, even when binding with compiled code (reference: the 2011 NumPy array paper, which you already have notes on). Also provides basic arithmetic |
| **SciPy** | Efficient **linear algebra, sparse matrices, special functions, basic statistics**. Has bindings for **Fortran-based standard packages such as LAPACK**, which matters for **easy installation and portability** since shipping Fortran-based libraries across platforms is hard |
| **Cython** | A language for **combining C with Python**. Gives the **speed of compiled languages with Python-like syntax**, and is used to **bind compiled libraries** without boilerplate Python/C extension code |

**Connection to your other notes:** Views and strides (NumPy 2011), sparse matrices and LAPACK wrappers (SciPy 1.0), and Cython as glue (SciPy 1.0) all appear here.

---

## 4. Pages 3-4: Code Design (The Most Important Section)

### 4.1 "Objects specified by interface, not by inheritance"
- To make it easy to use **external objects** with scikit-learn, **inheritance is not enforced**. Instead, **code conventions** provide a consistent interface. (If your class has the right methods, it works: "duck typing".)

### 4.2 The core objects

| Object | Methods | Meaning |
|---|---|---|
| **Estimator** (the central object) | **`fit(X, y=None)`** | Learns from data. `X` is the input array; `y` (labels) is optional, only for supervised problems |
| **Supervised estimator** (for example an SVM classifier) | **`predict(X)`** | Predicts labels or values for new data |
| **Transformer** (for example PCA) | **`transform(X)`** | Returns **modified input data** (for example reduced to fewer dimensions) |
| Many estimators | **`score(X, y)`** | An **increasing evaluation of goodness of fit** (higher is better): a log-likelihood or a **negated loss function** |
| **Cross-validation iterator** | Yields `(train_indices, test_indices)` | Splits the data; examples: **K-fold, leave-one-out, stratified** cross-validation |

**The pattern in code (a modern view of the paper's idea):**
```python
model = SomeEstimator(hyperparameter=value)   # configure
model.fit(X_train, y_train)                   # learn
y_pred = model.predict(X_test)                # use (supervised)
X_new = transformer.fit(X).transform(X)       # use (transformer)
model.score(X_test, y_test)                   # evaluate
```
This tiny interface is why you can **swap one algorithm for another by changing one line**.

### 4.3 Model selection
- **`GridSearchCV`** ("CV" = cross-validated): wrap any estimator, give a **parameter grid**, and during `fit` it tries every combination using **cross-validation**, choosing the one that **maximizes the score** (the estimator's own `score` method). It can **distribute the computation to several cores**.
- After the search, `predict`, `score` or `transform` are **delegated to the tuned estimator**, so the `GridSearchCV` object itself **behaves like any other estimator**.
- **Efficiency tricks** for specific estimators: **warm restarts** or **regularization paths** (Friedman et al., 2010), provided through special classes such as **`LassoCV`**.
- **`Pipeline`**: chains several **transformers + a final estimator** into **one combined estimator** (for example dimension reduction, then a classifier). It acts as a standard estimator, so **`GridSearchCV` can tune parameters of every step at once**.

**Why this design is powerful (key insight):** Because `GridSearchCV` and `Pipeline` are themselves estimators, they **nest**: a `GridSearchCV` can wrap a `Pipeline` that contains a transformer and a classifier. This "composability" comes directly from the **consistent interface**.

---

## 5. Pages 4-5: High-Level Yet Efficient: Trade-Offs

The authors say scikit-learn is "mostly written in a high-level language" but "care has been taken to maximize computational efficiency."

### 5.1 Benchmark setup (Table 1)
- **Data set:** **Madelon** (Guyon et al., 2004): **4,400 instances, 500 attributes**. "Quite large, but small enough for most algorithms to run."
- **Compared libraries:** scikit-learn, **MLPy**, **PyBrain**, **PyMVPA**, **MDP**, **Shogun**.
- Time in **seconds** (lower is better).

| Algorithm | scikit-learn | mlpy | pybrain | pymvpa | mdp | shogun |
|---|---|---|---|---|---|---|
| Support Vector Classification | **5.2** | 9.47 | 17.5 | 11.52 | 40.48 | 5.63 |
| Lasso (LARS) | **1.17** | 105.3 | - | 37.35 | - | - |
| Elastic Net | **0.52** | 73.7 | - | 1.44 | - | - |
| k-Nearest Neighbors | 0.57 | 1.41 | - | **0.56** | 0.58 | 1.36 |
| PCA (9 components) | **0.18** | - | - | 8.93 | 0.47 | 0.33 |
| k-Means (9 clusters) | 1.34 | 0.79 | ⋆ | - | 35.75 | **0.68** |
| **License** | **BSD** | GPL | BSD | BSD | BSD | GPL |

`-` = not implemented. `⋆` = does not converge within 1 hour.

### 5.2 How to read the table
- scikit-learn is **fastest** on **SVC, LARS, Elastic Net and PCA**.
- **kNN** is a near tie (0.57 vs 0.56 for pymvpa, 0.58 for mdp).
- **k-means is slower** than mlpy (0.79) and shogun (0.68). The authors explain why (see 5.3).
- scikit-learn **implements every algorithm in the table**, while others have gaps (`-`), which shows its **breadth**.
- **License row:** MLPy and Shogun are GPL; scikit-learn is BSD (matches the project vision).

### 5.3 Why it performs as it does (algorithm by algorithm)

| Algorithm | Explanation from the paper |
|---|---|
| **SVM** | All packages call **libsvm** underneath. scikit-learn is faster because: (1) its **bindings avoid memory copies** and have **up to 40% less overhead** than the original libsvm Python bindings; (2) it **patches libsvm** to be more efficient on **dense data**, use a **smaller memory footprint** and make better use of **memory alignment and pipelining** in modern processors. The patched version also adds features such as **per-sample weights** |
| **LARS** (Lasso via Least Angle Regression) | **Iteratively refining the residuals instead of recomputing them** gives **2-10× gains** over the **reference R implementation** (Hastie and Efron, 2004). **PyMVPA** uses the R implementation through **Rpy** and "pays a heavy price to memory copies" (37.35 s) |
| **Elastic Net** | Uses **coordinate descent**; reaches **the same order of performance as the highly optimized Fortran `glmnet`** on **medium-scale** problems. Limited on very large problems because it **does not use the KKT conditions to define an active set** |
| **kNN** | Builds a **ball tree** (Omohundro, 1989) of samples, but uses a **more efficient brute-force search in large dimensions** (tree structures lose their advantage in high dimensions) |
| **PCA** | For medium to large data sets, uses a **truncated PCA based on random projections** (Rokhlin et al., 2009) |
| **k-means** | Implemented in **pure Python**; performance is limited because **NumPy array operations take multiple passes over the data** |

**Simple explanation of the terms:**
- **Coordinate descent:** optimize one parameter at a time, cycling through them.
- **Active set / KKT:** a trick to ignore parameters that are exactly zero in sparse models, so each step is cheaper (not used here, hence the large-problem limit).
- **Ball tree:** a tree that partitions points in space to find nearest neighbours quickly.
- **Randomized PCA:** approximates the top principal components using random projections, much cheaper than a full SVD.

---

## 6. Page 5: Conclusion

- scikit-learn exposes **many supervised and unsupervised algorithms through a consistent, task-oriented interface**, so **methods can be compared easily** for a given application.
- Because it relies on the **scientific Python ecosystem**, it integrates with **applications outside traditional statistical data analysis**.
- The algorithms, written in a high-level language, can be **building blocks** for use-specific approaches (example: **medical imaging**, Michel et al. 2011, fMRI-based inference of brain states).
- **Future work:** **online learning**, to scale to large data sets.

---

## 7. Modern Update (What Changed Since 2011)

These points are **not from the paper**. They are orientation notes from my own knowledge, so check the current scikit-learn docs for details.

| In the paper (2011) | Today |
|---|---|
| Release 0.8, 81% coverage | Version 1.x; the library is far larger |
| `GridSearchCV`, `Pipeline`, CV iterators | Still core. Cross-validation tools now live in **`sklearn.model_selection`** (`KFold`, `cross_val_score`, `GridSearchCV`, `RandomizedSearchCV`, and more) |
| "Future work: online learning" | Many estimators now support **`partial_fit`** (incremental learning), and there are **histogram-based gradient boosting** models for larger data |
| k-means in pure Python | Later versions implement k-means in **Cython** (with parallelism) for speed |
| "Depends only on NumPy and SciPy" | It now also relies on a few other packages (for example **joblib** for parallelism) |
| Interface "by convention, not inheritance" | The convention is the same, but the recommended way to build custom estimators is to **inherit from `BaseEstimator`** (and `ClassifierMixin`, `TransformerMixin`, etc.) to get `get_params`/`set_params` and cloning |
| Website on SourceForge | scikit-learn.org and GitHub |

**Good follow-up reading:** the authors later wrote **"API design for machine learning software: experiences from the scikit-learn project" (Buitinck et al., 2013)**, which explains the estimator/transformer/predictor design in depth. (Cited from memory; verify the reference before you rely on it.)

---

## 8. Quick Revision Sheet

### 8.1 The interface in one table

| Role | Required method | Returns |
|---|---|---|
| **Estimator** | `fit(X, y=None)` | Fitted estimator (`self`) |
| **Predictor** (supervised) | `predict(X)` | Predicted labels/values |
| **Transformer** | `transform(X)` | Transformed data |
| Evaluation | `score(X, y)` | Higher is better |
| **CV iterator** | (iteration) | Pairs of train/test indices |
| **GridSearchCV** | `fit` (does the search), then delegates | Behaves like the tuned estimator |
| **Pipeline** | `fit` / `predict` / `transform` | Behaves like one combined estimator |

### 8.2 Key terms

| Term | Meaning |
|---|---|
| **Estimator** | Any object that learns from data via `fit` |
| **Transformer** | An estimator whose output is modified data (PCA, scalers) |
| **Cross-validation** | Splitting data repeatedly into train/test to estimate performance reliably |
| **K-fold / leave-one-out / stratified** | Types of CV split (stratified keeps class proportions) |
| **Grid search** | Trying all combinations of listed hyperparameter values |
| **Pipeline** | A chain of transformers plus a final estimator |
| **Warm restart / regularization path** | Reusing the previous solution to fit the next parameter value fast (`LassoCV`) |
| **BSD license** | Permissive open-source license (allows commercial use) |
| **GPL / copyleft** | License requiring derived works to be open too |
| **LibSVM / LibLinear** | C++ libraries for SVMs / large linear classifiers |
| **Cython** | Python-like language compiled to C |
| **Madelon** | The 4,400 × 500 benchmark data set |

### 8.3 Key numbers

| Fact | Value |
|---|---|
| Test coverage at release 0.8 | 81% |
| User guide | about 300 pages |
| Examples | 60+ |
| SVM binding overhead reduction | up to 40% |
| LARS speedup vs R reference | 2-10× |
| Benchmark data | Madelon: 4,400 instances, 500 attributes |
| Fastest in Table 1 | SVC 5.2 s, LARS 1.17 s, Elastic Net 0.52 s, PCA 0.18 s |
| Slower in Table 1 | k-means 1.34 s (vs 0.68 s Shogun, 0.79 s mlpy) |

### 8.4 Five big ideas of the paper
1. **Consistent API:** `fit` / `predict` / `transform` / `score` across all algorithms, specified by **interface, not inheritance**.
2. **Composability:** `Pipeline` and `GridSearchCV` are estimators themselves, so model selection and preprocessing combine cleanly.
3. **Built on the scientific Python stack** (NumPy, SciPy, Cython) with minimal dependencies and **compiled code where it counts**.
4. **Solid over broad:** unit tests, static analysis, documentation, BSD license, community development.
5. **High-level but fast:** avoiding copies, patching libsvm, residual updates in LARS, randomized PCA and good algorithm choices make it competitive.

---

## 9. Self-Test Questions

1. What kind of problems is scikit-learn designed for, and who is the target audience?
2. Name the four differences between scikit-learn and other Python ML toolboxes given in the introduction.
3. Which two C++ libraries does scikit-learn include, and for what?
4. What does the "Code quality" principle say about features vs solid implementations?
5. Why does the BSD license restrict some code reuse? Give the example in the paper.
6. What are the roles of NumPy, SciPy and Cython in scikit-learn?
7. What does "objects specified by interface, not by inheritance" mean?
8. What methods define an estimator, a predictor and a transformer?
9. What does `score` return and what must be true about its direction?
10. What is a cross-validation iterator and what does it produce?
11. How does `GridSearchCV` work, and why can it be used "as any other estimator"?
12. What is special about `LassoCV`?
13. What does `Pipeline` allow, and how does it interact with `GridSearchCV`?
14. On which data set was Table 1 computed, and what are its dimensions?
15. Why is scikit-learn's SVM faster than other packages that also call libsvm?
16. Why is PyMVPA's LARS so slow in Table 1?
17. Why is the elastic-net implementation limited on very large problems?
18. Why does the kNN implementation sometimes use brute force?
19. Why is scikit-learn's k-means slower than mlpy and Shogun in Table 1?
20. What future work do the authors mention?

<details>
<summary>Answers</summary>

1. Medium-scale supervised and unsupervised problems; non-specialists in the software and web industries and in fields like biology and physics.
2. (i) BSD license; (ii) includes compiled code for efficiency (unlike MDP and PyBrain); (iii) depends only on NumPy and SciPy (unlike PyMVPA's optional R and Shogun); (iv) imperative programming (unlike PyBrain's data-flow framework).
3. LibSVM (support vector machines) and LibLinear (generalized linear models / large linear classification).
4. The goal is to provide solid implementations rather than as many features as possible, ensured by unit tests (81% coverage at 0.8), static analysis tools (pyflakes, pep8), consistent naming and NumPy-style docs.
5. Copyleft code cannot be used, for example the GSL.
6. NumPy: base data structure for data and parameters (view-based, limits copies). SciPy: linear algebra, sparse matrices, special functions, statistics, Fortran bindings such as LAPACK. Cython: speed of compiled code with Python-like syntax and bindings to compiled libraries.
7. External objects don't have to inherit from a scikit-learn base class; they just follow the convention (the right methods) to work with the library.
8. Estimator: `fit`. Predictor (supervised): `predict`. Transformer: `transform`.
9. An increasing evaluation of goodness of fit (higher is better), such as a log-likelihood or a negated loss.
10. An object that yields pairs of train and test indices to split data (K-fold, leave-one-out, stratified).
11. You wrap an estimator and a parameter grid; `fit` uses cross-validation to select the parameters maximizing the score, then predict/score/transform are delegated to the tuned estimator, so it behaves like any estimator.
12. It exploits properties like warm restarts and regularization paths to make cross-validation more efficient.
13. It chains transformers and a final estimator into one combined estimator (behaving like a standard estimator), so `GridSearchCV` can tune parameters of all steps.
14. Madelon: 4,400 instances and 500 attributes.
15. Bindings avoid memory copies (up to 40% less overhead than the original), and libsvm is patched for dense data, smaller memory footprint and better memory alignment and pipelining.
16. It uses the R implementation through Rpy and pays a heavy price for memory copies.
17. It does not use the KKT conditions to define an active set.
18. It builds a ball tree but switches to brute-force search in high dimensions because that is more efficient there.
19. It is implemented in pure Python, and NumPy array operations take multiple passes over the data.
20. Online learning, to scale to large data sets.

</details>

---

## 10. Practice Code (Modern scikit-learn)

```python
import time
import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.cluster import KMeans
from sklearn.datasets import make_classification, make_regression
from sklearn.decomposition import PCA
from sklearn.linear_model import ElasticNet, LassoCV
from sklearn.model_selection import GridSearchCV, KFold, cross_val_score, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

# ---------- 1. The estimator interface: fit / predict / score ----------
X, y = make_classification(n_samples=1000, n_features=20, n_informative=5, random_state=0)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, random_state=0)

clf = SVC(C=1.0)                      # configure (hyperparameters in the constructor)
clf.fit(X_tr, y_tr)                   # learn
print(clf.predict(X_te)[:5])          # predict
print(clf.score(X_te, y_te))          # score: higher is better

# swapping algorithms = changing one line
for model in [SVC(), KNeighborsClassifier()]:
    print(type(model).__name__, model.fit(X_tr, y_tr).score(X_te, y_te))

# ---------- 2. Transformers: fit then transform ----------
pca = PCA(n_components=5)
X_small = pca.fit(X_tr).transform(X_tr)       # same as pca.fit_transform(X_tr)
print(X_small.shape)

# ---------- 3. Cross-validation iterator ----------
kf = KFold(n_splits=5, shuffle=True, random_state=0)
for train_idx, test_idx in kf.split(X):       # pairs of train/test indices (the paper's CV iterator)
    pass
print(cross_val_score(SVC(), X, y, cv=kf).mean())

# ---------- 4. Pipeline + GridSearchCV: tune all steps at once ----------
pipe = Pipeline([
    ("scale", StandardScaler()),
    ("pca", PCA()),
    ("svc", SVC()),
])
param_grid = {
    "pca__n_components": [5, 10, 15],         # step name + "__" + parameter name
    "svc__C": [0.1, 1, 10],
}
search = GridSearchCV(pipe, param_grid, cv=5, n_jobs=-1)   # n_jobs=-1: use all cores
search.fit(X_tr, y_tr)
print(search.best_params_, search.score(X_te, y_te))       # the search object acts like an estimator

# ---------- 5. LassoCV: efficient CV along a regularization path ----------
Xr, yr = make_regression(n_samples=500, n_features=50, n_informative=5, noise=5, random_state=0)
lasso = LassoCV(cv=5).fit(Xr, yr)
print("chosen alpha:", lasso.alpha_, "| non-zero coefficients:", np.sum(lasso.coef_ != 0))

# ---------- 6. Your own estimator: follow the convention ----------
class NearestMeanClassifier(BaseEstimator, ClassifierMixin):
    """Predict the class whose mean is closest. The paper says inheritance is not required,
    but modern practice is to inherit BaseEstimator to get get_params/set_params/clone."""
    def fit(self, X, y):
        self.classes_ = np.unique(y)
        self.means_ = np.array([X[y == c].mean(axis=0) for c in self.classes_])
        return self                                   # fit returns self
    def predict(self, X):
        d = ((X[:, None, :] - self.means_[None, :, :]) ** 2).sum(axis=2)
        return self.classes_[d.argmin(axis=1)]

print(cross_val_score(NearestMeanClassifier(), X, y, cv=5).mean())   # works with CV tools

# ---------- 7. A mini Table-1-style benchmark (Madelon-like data: 4400 x 500) ----------
Xb, yb = make_classification(n_samples=4400, n_features=500, n_informative=5,
                             n_redundant=15, random_state=0)
def timeit(name, fn):
    t0 = time.perf_counter(); fn(); print(f"{name:<22}{time.perf_counter() - t0:6.2f} s")

timeit("SVC",                 lambda: SVC().fit(Xb, yb))
timeit("ElasticNet",          lambda: ElasticNet().fit(Xb, yb))
timeit("kNN (fit+predict)",   lambda: KNeighborsClassifier().fit(Xb, yb).predict(Xb))
timeit("PCA (9 comp.)",       lambda: PCA(n_components=9).fit(Xb))
timeit("KMeans (9 clusters)", lambda: KMeans(n_clusters=9, n_init=10, random_state=0).fit(Xb))
# Timings will differ from the paper (different hardware, 13+ years of library improvements).
```

**Suggested exercises:**
1. Replace `SVC` with `LogisticRegression` and `RandomForestClassifier` in the loop from step 1 and compare scores. Notice that nothing else changes.
2. Add a second transformer to the pipeline (for example `SelectKBest`) and add its parameter to `param_grid`.
3. Write your own transformer class with `fit` and `transform`, put it into a `Pipeline`, and run `GridSearchCV` over one of its parameters.
4. Compare `PCA(n_components=9, svd_solver="full")` with `svd_solver="randomized"` on the benchmark data to see the effect of the randomized algorithm the paper mentions.
5. Use `partial_fit` on `SGDClassifier` with batches of data to try the "online learning" idea listed as future work.

---

## 11. Reading Order for Your Papers

| Order | Paper | You learn |
|---|---|---|
| 1 | NumPy array (2011) | How arrays work in memory |
| 2 | Array programming with NumPy (2020) | NumPy's role and the array-protocol ecosystem |
| 3 | SciPy 1.0 (2020) | The algorithm layer |
| 4 | pandas (2010) | Labelled tables and time series |
| 5 | Jupyter (2016) | Interactive, reproducible notebooks |
| 6 | **scikit-learn (2011)** | **Classical machine learning with a consistent API** |
| 7 | Attention Is All You Need (2017) | The Transformer architecture |
| 8 | PyTorch 2 (2024) | How models are compiled for speed |

*A natural study flow:* NumPy → pandas → **scikit-learn** (classical ML) → Transformer (deep learning) → PyTorch 2 (making it fast).

---

*Notes prepared from "Scikit-learn: Machine Learning in Python" (Pedregosa et al., JMLR 12, 2825-2830, 2011). Section 7 (modern update) and Section 10 (practice code) are my own additions for orientation and are not claims from the paper.*
