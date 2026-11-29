# Data Structures for Statistical Computing in Python (pandas): Detailed Notes

**Author:** Wes McKinney (AQR Capital Management, LLC)
**Published in:** Proceedings of the 9th Python in Science Conference (SciPy 2010), pp. 56-61
**License:** Creative Commons Attribution (open access)
**Index terms:** data structure, statistics, R

**Where it fits in your reading list:**

| Paper | Role |
|---|---|
| NumPy array (2011) and NumPy review (2020) | The array foundation |
| SciPy 1.0 (2020) | Algorithms on top of NumPy |
| **pandas (this paper, 2010)** | **Labelled, table-like data structures on top of NumPy** |

> **Important note:** This is the *original* 2010 paper. The pandas API has changed a lot since. Many names used here (`fromcsv`, `valid`, `WidePanel`, `LongPanel`, `DateRange`, `ols`) no longer exist or have been renamed. Section 12 of these notes maps the old names to the modern ones.

---

## 0. One-Paragraph Summary

Statistical data usually comes as **tables** with labelled rows and columns, but NumPy arrays are meant for **homogeneous** data and have no labels. R's `data.frame` handles this well, which is a big reason statisticians prefer R. **pandas** brings that idea into Python: labelled 1D, 2D and 3D data structures (**Series, DataFrame, Panel**) built on NumPy, with **automatic data alignment by label**, **NaN-based missing data handling**, **joins**, **group-by**, **time series tools** and an **OLS regression** that works directly on these objects. The paper explains the design decisions and compares with R.

---

## 1. Page 1: Abstract and Introduction

### 1.1 The paper's aim
- Practical issues of working with data sets common to **finance, statistics and related fields**.
- pandas is "a new library" meant to **ease working with such data** and give **fundamental building blocks for statistical models**.
- Covers specific **design issues** with examples and **comparisons with R**, then future directions.

### 1.2 The state of Python for statistics in 2010
- Python was increasingly used where **R, MATLAB, Stata, SAS** dominated.
- Helping factors:
  - **Maturity and stability** of NumPy, SciPy and others.
  - Good **documentation**.
  - "**Kitchen-sink**" distributions (EPD, Python(x,y)) that install everything at once.
  - **matplotlib + IPython** gives an interactive environment with visualization.
- But **adoption for applied statistical modeling was slow**.

### 1.3 Why statisticians still chose R
- Python lacked **libraries implementing standard models** and a **cohesive framework** for specifying models.
- New developments existed: **econometrics** (statsmodels), **Bayesian** (PyMC), **machine learning** (scikits.learn, the early name of scikit-learn).
- Still hard to leave R because of its **domain-specific design** and the **breadth of well-vetted libraries on CRAN**.
- The author's belief: Python could become a **superior** environment for data analysis.

### 1.4 What the paper focuses on
- **Data structures and tools for in-memory data sets** (the building blocks for statistical models).
- pandas was "initially developed for **quantitative finance**", so examples come mostly from **time series and cross-sectional** financial data.
- **Name origin:** "pandas" comes from **panel data**, the statistics and econometrics term for **3-dimensional** data sets.

---

## 2. Pages 1-2: Statistical Data Sets

### 2.1 Tabular format
- Data usually arrives as a **2D table**: rows are observations, columns are named fields.
- An observation is usually identified uniquely by **one or more values or labels**.

### 2.2 Example data set
Two stocks (GOOG, AAPL) over four days (28-31 December 2009), with fields **item, date, price, volume**.

### 2.3 Option 1: NumPy structured arrays
```python
>>> data
array([('GOOG', '2009-12-28', 622.87, 1697900.0), ...],
      dtype=[('item', '|S4'), ('date', '|S10'),
             ('price', '<f8'), ('volume', '<f8')])
>>> data['price']
array([622.87, 619.4, 622.73, 619.98, 211.61, 209.1, 211.64, 210.73])
```
- They work, but "do not provide the same level of flexibility and ease of use as other statistical environments."
- **Major issue:** they **do not integrate well with the rest of NumPy**, which is built for **arrays of homogeneous dtype**.

(This is the structured array feature from the 2011 NumPy paper you already have notes on.)

### 2.4 Option 2: R's `data.frame`
- Stores **mixed-type** data. R and its libraries were **built around** it, so operations feel natural.
- It is **flexible in size** (you can add columns easily).

```r
> df <- read.csv('data')
> df$ind <- df$item == "GOOG"        # add a boolean column
```

### 2.5 Option 3: pandas `DataFrame`
- A similarly named class implementing much of the R functionality **plus important enhancements, notably built-in data alignment**.

```python
>>> data = DataFrame.fromcsv('data', index_col=None)     # old API
>>> data['ind'] = data['item'] == 'GOOG'                 # same idea as R
```

**Reshaping with `pivot`:**
```python
>>> df = data.pivot('date', 'item', 'value')
#              AAPL   GOOG
# 2009-12-28   211.6  622.9
# 2009-12-29   209.1  619.4
# ...
```
Long format (one row per date-item pair) becomes **wide** format (dates as rows, tickers as columns).

### 2.6 Categorical data
- Used to **group identifiers into broader categories**, for example stock tickers by **country** and **industry**.
- A `cats` DataFrame maps tickers to country and industry:

| Ticker | Country | Industry |
|---|---|---|
| AAPL, IBM, SAP, GOOG | US, US, DE, US | TECH |
| C, SCGLY, BAR, DB | US, FR, UK, DE | FIN |
| VW, RNO, F, TM | DE, FR, US, JP | AUTO |

---

## 3. Page 2: The pandas Data Model

### 3.1 Core idea
> "The pandas data structures internally **link the axes of an ndarray with arrays of unique labels**."

- The labels live in an **`Index`** object: a **1D ndarray subclass implementing an ordered set**.
- In the stock example, row labels are just sequential numbers and column labels are the field names.

### 3.2 How an Index stores labels (two ways)
1. As an **ndarray** (ordered values).
2. As a **dict** mapping each label to its integer position.

```python
>>> index = Index(['a', 'b', 'c', 'd', 'e'])
>>> index.indexMap
{'a': 0, 'b': 1, 'c': 2, 'd': 3, 'e': 4}
>>> 'a' in index
True
```
- Because of the dict, labels must be **unique and hashable**.
- Benefit: **lookups and membership tests take constant time (O(1))**.

### 3.3 Why labels matter
Labels provide **alignment** when combining differently-labelled objects.

### 3.4 Dimensions: a pragmatic design
- Specialized structures for **1D, 2D and 3D** data (Series, DataFrame, Panel), each with useful handling semantics for **interactive research and system building**.
- A general N-dimensional structure "would be useful in some cases", but **data above 3 dimensions is very uncommon** in statistics and econometrics, and **2D is by far the most common**.
- Design approach: **pragmatic, driven by application needs**, easy to use, and **idiomatically similar to other statistical environments such as R**.

---

## 4. Pages 2-3: Data Alignment

### 4.1 The problem
Working with **related but differently-sized data sets** (for example time series over different date ranges, or data series over different sets of entities) forces you to **line up data points first**.

### 4.2 Example: two Series with different labels
`s1` has labels AAPL, IBM, SAP, GOOG, C, SCGLY, BAR, DB, VW. `s2` has AAPL, BAR, C, DB, F, GOOG, IBM. They overlap partially.

**Manual way: `reindex`**
```python
>>> s1.reindex(s2.index)
AAPL    0.0440877763224
BAR     0.199741007422
C       0.137747485628
DB      0.281070058049
F       NaN            # s1 has no F
GOOG    0.112861123629
IBM     0.0496445829129
```

**Automatic way: just add them**
```python
>>> s1 + s2
AAPL    0.0686791008184
BAR     0.358165479807
C       0.16586702944
DB      0.367679872693
F       NaN
GOOG    0.26666583847
IBM     0.0833057542385
SAP     NaN
SCGLY   NaN
VW      NaN
```

**Key points:**
- Data are **automatically aligned by label**, then added.
- The result uses the **union** of both label sets, so **no information is lost**.
- Labels present in only one object give **NaN** (missing).

### 4.3 Cost and optimization
- The user pays **linear overhead** whenever automatic alignment occurs.
- **Reindexing can be avoided when Index objects are shared** between objects, an effective strategy for performance-sensitive code.
- Core algorithms were sped up with **Cython**.

**Why this matters:** This feature is the biggest difference from NumPy and from R's `data.frame`. "Built-in data alignment" is the enhancement the paper highlights most.

---

## 5. Page 3: Handling Missing Data

### 5.1 Why it matters
- Real data often has **missing observations** (for example related time series that start on different dates).
- Computing with missing data can make code **complicated** and **slow**.

### 5.2 The design choice: NaN, not MaskedArrays
- pandas uses **NaN** (Not a Number) rather than NumPy **MaskedArrays**, for **performance reasons**.
- NaN **propagates naturally** through floating-point operations and is **easy to detect** in algorithms.

**Drawbacks acknowledged:**
1. NaN **cannot be used in integer arrays**.
2. It is **not an intuitive "null" value** in object or string arrays.

### 5.3 NaN is "an implementation detail"
The user gets **API functions** to deal with missing data instead:

| Task | Old API in paper | Modern pandas |
|---|---|---|
| Drop missing values | `.valid()` | `.dropna()` |
| Replace with a value | `.fillna(0)` | `.fillna(0)` |
| Detect missing | `isnull(...)`, `notnull(...)` | `pd.isna` / `.isna()`, `.notna()` |

```python
>>> (s1 + s2).valid()        # 6 values remain (F, SAP, SCGLY, VW dropped)
>>> (s1 + s2).fillna(0)      # missing replaced by 0.0
```

### 5.4 Statistics skip missing data automatically
```python
>>> (s1 + s2).sum()          # 1.3103630754662747  (NaNs ignored)
>>> (s1 + s2).count()        # 6                   (non-missing values)
```
Common ndarray methods were **rewritten to exclude missing data**.

### 5.5 `isnull` vs `numpy.isnan`
`isnull` / `notnull` are better because they:
- work with **dtypes other than float**, and
- also detect other "missing" markers found in real data, such as Python's **`None`**.

### 5.6 Comparison with R
- R's **NA** ("Not Available") is **distinct from NaN**.
- Adding a special NA to NumPy "would be useful" but is "most likely too domain-specific to merit inclusion."

---

## 6. Page 3: Combining and Joining Data Sets

### 6.1 Idea
Link observations from one data set to another using a **merge key**. For similarly-indexed 2D data, the **row labels are the natural key**.

### 6.2 Join on the index
```python
>>> df1.join(df2)
#              AAPL   GOOG    MSFT   YHOO
# 2009-12-24   209    618.5   31     16.72
# 2009-12-28   211.6  622.9   31.17  16.88
# 2009-12-29   209.1  619.4   31.39  16.92
# 2009-12-30   211.6  622.7   30.96  16.98
# 2009-12-31   210.7  620     NaN    NaN       <- df2 has no row for this date
```
Missing rows become NaN (a **left join**: all rows of `df1` are kept).

### 6.3 Join on a column (like a SQL join)
```python
>>> data.join(cats, on='item')
```
Each stock row gets its **country** and **industry** looked up from `cats` using the `item` column. The paper says: "This is akin to a **SQL join** operation between two tables."

---

## 7. Pages 3-4: Categorical Variables and "Group By"

### 7.1 The idea
Run an operation (such as an aggregation) on **subsets of data defined by a categorical variable**. This is built into **R (`tapply`)** and **SQL (`GROUP BY`)**.

### 7.2 R vs pandas, same task: mean price per stock
**R:**
```r
> tapply(data, labels, mean)
   AAPL    GOOG
210.770 621.245
```
**pandas:**
```python
>>> data.groupby(labels).aggregate(np.mean)
AAPL    210.77
GOOG    621.245
```

### 7.3 Counting group sizes
```python
>>> s.groupby(ind).aggregate(len)
AUTO    1
FIN     4
TECH    4
```

### 7.4 Beyond aggregation: the `GroupBy` object
- In the general case, `groupby` takes **a function or mapping** to produce groups from an axis of a pandas object.
- Returning a **GroupBy object** supports more than aggregation, for example **`transform`**.

**Example: subtract the industry mean from each value (group demeaning)**
```python
demean = lambda x: x - x.mean()

def group_demean(obj, keyfunc):
    grouped = obj.groupby(keyfunc)
    return grouped.transform(demean)

>>> group_demean(s1, ind)
AAPL   -0.0328...
BAR     0.0358...
...
```
- `transform` returns a result **the same shape/labels as the input**, unlike `aggregate`, which **reduces** each group to one value.
- (VW is alone in AUTO, so its demeaned value is 0.0.)

---

## 8. Pages 4-5: Panel (3D) Data

### 8.1 What is panel data?
Data on **a set of individuals or entities over a time range**: for each entity and date, you observe **several variables**.
- **Balanced panel:** every entity has the same number of time observations.
- **Unbalanced panel:** different numbers of observations.
- Panel manipulation is important for building inputs to estimators such as **linear regression**.

### 8.2 Example: the Grunfeld data set
A classic econometrics data set: **10 firms** observed over **20 years (1935-1954)** with variables **capital, inv (investment), value**. Shown "stacked" (sorted by year).

### 8.3 Stacked vs wide form
| Form | Description | pandas class (2010) |
|---|---|---|
| **Stacked / long** | Tabular, one row per (firm, year) | `LongPanel` |
| **Wide** | Truly 3-dimensional: (item, major axis, minor axis) | `WidePanel` |

The data are really **3D**, identified by three keys: **firm, year and item (variable name)**.

```python
>>> lp = LongPanel.fromRecords(grunfeld, 'year', 'firm')
>>> wp = lp.toWide()
>>> wp
<class 'pandas.core.panel.WidePanel'>
Dimensions: 3 (items) x 20 (major) x 10 (minor)
Items: capital to value
Major axis: 1935 to 1954
Minor axis: 1 to 10
```

### 8.4 Working with the 3D form
```python
>>> wp['capital'].head()            # one item -> a 2D DataFrame
>>> wp.mean(axis='major')           # time-series mean for every (item, firm) pair
```
Descriptive statistics become easy once the data is in 3D form.

### 8.5 Dummy variables
- Constructing **dummy variables** (columns of 1s and 0s identifying dates or entities) for regressions can be hard, especially with **unbalanced** panels.
- Since the labels are all present, it can be written as **an instance method**.

---

## 9. Page 5: Implementing Statistical Models

### 9.1 The motivation
- **Data preparation and cleaning** is often the most tedious and time-consuming part of modeling.
- Ideally the **model class handles most of it**.
- In R, NA data can be auto-excluded in a regression, but you must still **align the data and put it in a data.frame**, or prepare 1D arrays of **equal length**.
- With pandas, labels let the model do the alignment for you.

### 9.2 The `ols` function
Ordinary least squares (OLS) regression was implemented for:
1. The **standard case** (no assumptions about regressors).
2. The **panel case**, with options for **entity and time dummy variables**.

A single function `ols` **infers the model type from the inputs**:
```python
>>> model = ols(y=Y, x=X)
>>> model.beta
AAPL        0.187984100742
GOOG        0.264882582521
MSFT        0.207564901899
intercept  -0.000896535166817
```
- If `Y` is a **DataFrame or dict of Series**, a **panel regression on stacked (pooled) data** is run, and `x` should be a WidePanel, LongPanel or dict of DataFrames.
- These objects hold everything needed to **construct the design matrices**, so the user only needs to formulate the model.

### 9.3 Rolling (moving-window) regression
```python
>>> model = ols(y=Y, x=X, window_type='rolling', window=250)
>>> model.beta
Index: 1103 entries, 2005-08-16 to 2009-12-31
Data columns: AAPL, GOOG, MSFT, intercept
```
- Window of **250 time periods** (about one trading year of daily data).
- `model.beta` becomes a **DataFrame of time series**, showing how relationships **change through time**.

---

## 10. Pages 5-6: Date/Time Handling

### 10.1 Why it needs special care
- Date and time manipulation can be **tedious and inefficient**. Tools in MATLAB, R and others are "**clumsy or underdeveloped**."
- Python has a built-in **`datetime`** type, usable at both Python and C/Cython level, so pandas builds on it.
- When NumPy's **`datetime64`** matures, the author will "reevaluate."

### 10.2 Comparison with `scikits.timeseries`
| | scikits.timeseries | pandas |
|---|---|---|
| Built on | **MaskedArray** | Index + NumPy arrays |
| Frequency | Intended for **fixed-frequency** series | **Makes no assumptions about dates** |
| Alignment | User must **align explicitly**; unaligned operations give unintuitive results | Automatic by label |
| Verdict | Fixed frequency can be faster but is "**rather rigid in practice**" | Intuitive with little overhead |

### 10.3 pandas tools for dates
When frequency matters, the user can **generate date ranges** or **conform a series to a frequency**:
- **`DateRange`**: a subclass of `Index` (so no conversion needed).
- **`DateOffset`**: subclasses implement general and domain-specific time increments (business month end, minutes, business days, and so on).

```python
>>> DateRange('1/1/2000', '1/1/2010', offset=BMonthEnd())
# business-month-end dates, length 120
```

### 10.4 Changing frequency: `asfreq`
```python
>>> monthly = df.asfreq(BMonthEnd())     # daily -> monthly (business month end)
```

### 10.5 Custom offsets and shifting
```python
>>> offset = Minute(12)
>>> DateRange('6/18/2010 8:00:00', '6/18/2010 12:00:00', offset=offset)   # every 12 minutes, 21 points
>>> monthly.shift(5, offset=Bay())     # shift monthly data forward by 5 business days
```
The paper says custom offsets and shifting are "not easily accomplished in scikits.timeseries."

### 10.6 Limitation acknowledged
- Using Python's built-in `datetime` could cause **performance issues with very large or high-frequency time series**.
- For typical finance and econometric uses, complicating datetime handling to fix this isn't justified. Specialized tools could be "a fruitful avenue for future development."
- (Later, pandas moved to NumPy's `datetime64` internally, as the author predicted he might.)

---

## 11. Page 6: Related Packages and Conclusions

### 11.1 Related packages
- **la (larry):** a **labeled ndarray** that closely mimics NumPy arrays. This differs from pandas, which is **driven by practical needs of time series and cross-sectional data** in finance, econometrics and statistics.
- Others mentioned: **tabular** (tabarray for 2D data) and **pydataframe**.
- **statsmodels:** pandas' regressions are "not intended to be comprehensive." The plan is to **work closely with scikits.statsmodels**. pandas may become a "**lite**" **dependency of statsmodels**, and a **superpackage** for statistical modeling is "not out of the question."

### 11.2 Conclusions
- Great opportunity to attract users of **R, MATLAB or other environments** to Python.
- The way: **robust, easy-to-use data structures that cohere with the rest of the scientific Python stack**.
- "pandas represents a solid step in the right direction."

---

## 12. Old API (2010) to Modern pandas Cheat Sheet

| In the paper (2010) | Modern pandas |
|---|---|
| `DataFrame.fromcsv('data', index_col=None)` | `pd.read_csv('data')` |
| `data.pivot('date', 'item', 'value')` | `data.pivot(index='date', columns='item', values='value')` |
| `Index.indexMap` (dict) | Internal hash table; use `index.get_loc(label)` |
| `s1.reindex(s2.index)` | Same: `s1.reindex(s2.index)` |
| `(s1 + s2).valid()` | `(s1 + s2).dropna()` |
| `isnull(x)` / `notnull(x)` | `pd.isna(x)` / `pd.notna(x)` |
| `df1.join(df2)` | Same |
| `data.join(cats, on='item')` | Same |
| `groupby(...).aggregate(np.mean)` | `groupby(...).agg('mean')` or `.mean()` |
| `grouped.transform(demean)` | Same |
| `LongPanel` / `WidePanel` | **Removed.** Use a DataFrame with a **MultiIndex** (stacked form) or `xarray` for true N-D |
| `lp.toWide()` | `df.unstack()` / `df.pivot(...)` |
| `ols(y=Y, x=X)` | `statsmodels.api.OLS(Y, X).fit()` (the `ols` function moved out of pandas) |
| Rolling `ols(... window_type='rolling')` | `statsmodels.regression.rolling.RollingOLS` |
| `DateRange(start, end, offset=BMonthEnd())` | `pd.date_range(start, end, freq='BME')` (older versions: `'BM'`) |
| `df.asfreq(BMonthEnd())` | `df.asfreq('BME')` or `df.resample('BME').last()` |
| `monthly.shift(5, offset=Bay())` | `monthly.shift(5, freq=pd.offsets.BDay())` |

---

## 13. Quick Revision Sheet

### Key terms

| Term | Meaning |
|---|---|
| **pandas** | Library of labelled data structures and statistical tools (name from "panel data") |
| **Series** | 1D labelled array |
| **DataFrame** | 2D labelled, mixed-type table (like R's `data.frame`) |
| **Panel** | 3D labelled structure (later removed from pandas) |
| **Index** | Ordered set of unique, hashable labels with O(1) lookup |
| **Data alignment** | Automatic matching of data by labels in operations |
| **reindex** | Conform an object to a new set of labels |
| **NaN** | Float "not a number", used as the missing value marker |
| **MaskedArray** | NumPy alternative for missing data (rejected for speed) |
| **Merge key / join** | Link rows of two data sets by label or column |
| **groupby** | Split data by a category, then aggregate or transform |
| **Aggregate vs transform** | Aggregate: one value per group. Transform: same shape as input |
| **Panel data** | Entities observed over time with multiple variables |
| **Stacked (long) vs wide** | Tabular layout vs true 3D layout |
| **Balanced / unbalanced panel** | Same / different number of time points per entity |
| **Dummy variables** | 0/1 indicator columns for dates or entities |
| **DateRange / DateOffset** | Date sequence generator / calendar-aware time increments |

### Design decisions and their reasons

| Decision | Reason | Cost |
|---|---|---|
| Labels attached to every axis | Enables automatic alignment | Linear overhead per aligned operation |
| NaN for missing data | Fast, propagates naturally | No NaN in integer arrays; unintuitive in strings or objects |
| Only 1D, 2D, 3D structures | Higher dimensions are very rare in statistics | Less general than an N-D array |
| Built on Python `datetime` | Easy to use in Python and Cython | Slow for huge or high-frequency data |
| Mimic R idioms | Familiar to statisticians | n/a |
| Cython for core algorithms | Speed | n/a |

### Five big ideas of the paper
1. Statistical data is **tabular and labelled**, and NumPy alone doesn't fit that well.
2. **Labels + automatic alignment** are pandas' signature feature.
3. **NaN-based missing data** with API helpers (`fillna`, `valid`, `isnull`) keeps things fast and simple.
4. **Join, groupby, pivot and transform** bring R and SQL-style data manipulation into Python.
5. Clean data structures let **models (OLS) do the data preparation**, and good **time-series tools** make finance applications natural.

---

## 14. Self-Test Questions

1. Why did the author say structured NumPy arrays are not enough for statistical data?
2. What does R provide that pandas modelled its `DataFrame` on? What did pandas add?
3. Where does the name "pandas" come from?
4. How does an `Index` store labels, and what does that make fast?
5. What happens when you add two Series with different label sets? Which labels end up in the result?
6. Why did the author choose NaN over MaskedArrays? Name two drawbacks.
7. How is `isnull` better than `numpy.isnan`?
8. What is the difference between `groupby(...).aggregate` and `groupby(...).transform`?
9. What is panel data? Explain balanced vs unbalanced.
10. What is the difference between "stacked" and "wide" panel forms?
11. What does the `ols` function do when `Y` is a DataFrame instead of a Series?
12. What is a rolling regression and what does `window=250` mean?
13. How does pandas' date handling differ from `scikits.timeseries`?
14. What performance limitation of datetime handling did the author admit?
15. How did the author see pandas' relationship with statsmodels?

<details>
<summary>Answers</summary>

1. They don't integrate well with the rest of NumPy, which is designed for homogeneous arrays, and they lack the flexibility and ease of use of other statistical environments.
2. R's `data.frame` (mixed-type, resizable table). pandas added built-in data alignment (among other enhancements).
3. From "panel data," the statistics and econometrics term for 3-dimensional data sets.
4. As an ndarray and as a dict mapping labels to integer positions; this makes lookups and membership tests constant time.
5. Data are aligned by label; the result has the union of labels; labels missing from either side give NaN.
6. For performance; NaN propagates naturally and is easy to detect. Drawbacks: NaN can't be used in integer arrays, and it isn't an intuitive null in object or string arrays.
7. It works with dtypes other than float and also detects other missing markers such as Python's `None`.
8. `aggregate` reduces each group to a single value; `transform` returns a result with the same shape and labels as the input (for example subtracting group means).
9. Data on entities observed over a time range with several variables. Balanced: same number of time observations per entity. Unbalanced: different numbers.
10. Stacked (long) is tabular, one row per entity-time pair; wide is the true 3D form (items × major axis × minor axis).
11. It runs a panel regression on stacked (pooled) data, with x as a WidePanel, LongPanel or dict of DataFrames.
12. A regression re-estimated over a moving window of the data; `window=250` uses 250 time periods per estimate, producing coefficients that change through time.
13. pandas makes no assumptions about date regularity and aligns automatically; scikits.timeseries is built on MaskedArray, targets fixed-frequency data and needs explicit alignment.
14. Python's built-in `datetime` may cause performance issues for very large or high-frequency time series.
15. Plan to work closely together; pandas would likely become a "lite" dependency of statsmodels, possibly part of a statistical modeling superpackage.

</details>

---

## 15. Practice Code in Modern pandas

```python
import numpy as np
import pandas as pd

# 1. Build the paper's example data
data = pd.DataFrame({
    "date":   ["2009-12-28", "2009-12-29", "2009-12-30", "2009-12-31"] * 2,
    "item":   ["GOOG"] * 4 + ["AAPL"] * 4,
    "value":  [622.87, 619.40, 622.73, 619.98, 211.61, 209.10, 211.64, 210.73],
    "volume": [1697900, 1424800, 1465600, 1219800, 23003100, 15868400, 14696800, 12571000],
})
data["ind"] = data["item"] == "GOOG"              # add a boolean column (like R's df$ind)

# 2. Pivot: long -> wide
wide = data.pivot(index="date", columns="item", values="value")
print(wide)

# 3. Data alignment
s1 = pd.Series({"AAPL": 0.044, "IBM": 0.050, "SAP": 0.101, "GOOG": 0.113,
                "C": 0.138, "SCGLY": 0.037, "BAR": 0.200, "DB": 0.281, "VW": 0.040})
s2 = pd.Series({"AAPL": 0.025, "BAR": 0.158, "C": 0.028, "DB": 0.087,
                "F": 0.004, "GOOG": 0.154, "IBM": 0.034})
total = s1 + s2                                    # union of labels, NaN where missing
print(total)

# 4. Missing data
print(total.dropna())                              # was .valid()
print(total.fillna(0))
print(total.sum(), total.count())                  # NaNs skipped: 1.3103..., 6
print(total.isna())

# 5. Join on index and on a column
df1 = pd.DataFrame({"AAPL": [209, 211.6], "GOOG": [618.5, 622.9]},
                   index=["2009-12-24", "2009-12-28"])
df2 = pd.DataFrame({"MSFT": [31, 31.17]}, index=["2009-12-24", "2009-12-31"])
print(df1.join(df2))                               # left join on index

cats = pd.DataFrame({"country": ["US", "US"], "industry": ["TECH", "TECH"]},
                    index=["GOOG", "AAPL"])
print(data.join(cats, on="item"))                  # SQL-like join on a column

# 6. groupby: aggregate and transform
print(data.groupby("item")["value"].agg("mean"))   # AAPL 210.77, GOOG 621.245
industry = pd.Series({"AAPL": "TECH", "IBM": "TECH", "SAP": "TECH", "GOOG": "TECH",
                      "C": "FIN", "SCGLY": "FIN", "BAR": "FIN", "DB": "FIN", "VW": "AUTO"})
print(s1.groupby(industry).agg(len))               # group sizes
demeaned = s1.groupby(industry).transform(lambda x: x - x.mean())
print(demeaned)

# 7. Panel-style data: use a MultiIndex DataFrame instead of Panel
rng = np.random.default_rng(0)
idx = pd.MultiIndex.from_product([range(1935, 1945), range(1, 4)], names=["year", "firm"])
panel = pd.DataFrame(rng.random((30, 2)), index=idx, columns=["inv", "capital"])
print(panel.groupby(level="firm").mean())          # time mean per firm (like wp.mean(axis='major'))
print(panel["capital"].unstack("firm").head())     # wide form for one item

# 8. OLS with statsmodels (replaces pandas' old ols)
import statsmodels.api as sm
X = pd.DataFrame(rng.normal(size=(500, 3)), columns=["AAPL", "GOOG", "MSFT"])
Y = X @ [0.19, 0.26, 0.21] + rng.normal(scale=0.1, size=500)
model = sm.OLS(Y, sm.add_constant(X)).fit()
print(model.params)

# 9. Date/time tools
dates = pd.date_range("2000-01-01", "2009-12-31", freq="BME")   # 'BM' in older pandas
print(len(dates))                                                # 120
daily = pd.DataFrame({"AAPL": rng.random(250)},
                     index=pd.bdate_range("2009-01-01", periods=250))
monthly = daily.asfreq("BME")                                    # conform to monthly freq
print(monthly.shift(5, freq=pd.offsets.BDay()).head())
print(pd.date_range("2010-06-18 08:00", "2010-06-18 12:00", freq="12min"))   # 21 points
```

---

## 16. Reading Order for the Four Papers

| Order | Paper | You learn |
|---|---|---|
| 1 | NumPy array (2011) | How the array works in memory |
| 2 | Array programming with NumPy (2020) | NumPy's role and the array-protocol ecosystem |
| 3 | SciPy 1.0 (2020) | The algorithm layer and how the project is run |
| 4 | **pandas (2010)** | **Labelled tables and time series on top of NumPy** |

---

*Notes prepared from "Data Structures for Statistical Computing in Python" (Wes McKinney, Proc. of the 9th Python in Science Conf., 2010), licensed under CC BY. The paper's code reflects the 2010 API; modern equivalents are given in Section 12 and the practice code.*
