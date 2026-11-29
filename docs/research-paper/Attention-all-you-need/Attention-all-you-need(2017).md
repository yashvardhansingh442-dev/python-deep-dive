# Attention Is All You Need: Detailed Notes

**Authors:** Ashish Vaswani, Noam Shazeer, Niki Parmar, Jakob Uszkoreit, Llion Jones, Aidan N. Gomez, Łukasz Kaiser, Illia Polosukhin (Google Brain, Google Research, University of Toronto)
**Published in:** 31st Conference on Neural Information Processing Systems (NIPS 2017), Long Beach, CA
**arXiv:** 1706.03762 (this copy is v7, August 2023)
**Code:** `tensor2tensor` (github.com/tensorflow/tensor2tensor)

**Where it fits in your reading list:** This is the **Advanced, deep-learning** paper from my first list (number 13). The earlier papers you have notes on were about the Python scientific stack. This one is the architecture behind modern AI (GPT, BERT, and most large language models). Its main math is matrix multiplication and softmax, which you know from your linear algebra study.

---

## 0. One-Paragraph Summary

Before this paper, the best models for sequence tasks (such as translation) used **recurrent** (RNN, LSTM, GRU) or **convolutional** networks, often with attention added on top. The authors propose the **Transformer**, which uses **only attention**: no recurrence, no convolutions. Because every position can be processed **in parallel**, it trains much faster and gets better translation scores (**28.4 BLEU English-German**, **41.8 BLEU English-French**). Key ideas: **scaled dot-product attention**, **multi-head attention**, **positional encodings**, **residual connections + layer normalization**, and a **masked decoder** for generation. It also works on English constituency parsing, showing it is not limited to translation.

---

## 1. Page 1: Abstract

### 1.1 What the abstract says
- **Dominant models** for "sequence transduction" (turning one sequence into another, for example translation) were **complex RNNs or CNNs** with an **encoder and a decoder**. The best also connected the two through **attention**.
- The paper proposes the **Transformer**: "based **solely on attention mechanisms**, dispensing with recurrence and convolutions entirely."
- Claims: **superior quality**, **more parallelizable**, **significantly less training time**.

### 1.2 Headline numbers

| Task | Result |
|---|---|
| WMT 2014 English-to-German | **28.4 BLEU**, improving over the best existing results (including ensembles) by **over 2 BLEU** |
| WMT 2014 English-to-French | **41.8 BLEU** (new single-model state of the art) after **3.5 days on eight GPUs**, a small fraction of the training cost of the best earlier models |
| English constituency parsing | Works well with both large and limited training data |

> **Heads-up on an inconsistency in the paper:** Section 6.1 says the big model gets **41.0** BLEU on English-French, but the abstract and Table 2 say **41.8**. Table 2 and the abstract are the numbers usually quoted (41.8).

### 1.3 Contribution note (footnote on page 1)
Authors are marked as equal contributors with a random listing order. In summary: **Jakob** proposed replacing RNNs with self-attention. **Ashish and Illia** designed and implemented the first Transformer models. **Noam** proposed scaled dot-product attention, multi-head attention and the parameter-free position representation. **Niki** tuned and evaluated model variants. **Llion** built the initial codebase and visualizations. **Łukasz and Aidan** built `tensor2tensor`.

---

## 2. Page 2: Introduction and Background

### 2.1 The state of the art before this paper
- **RNNs, LSTMs and GRUs** were "firmly established" for sequence modeling, language modeling and machine translation.
- Many efforts kept pushing recurrent language models and encoder-decoder architectures.

### 2.2 The problem with recurrence
Recurrent models compute along **symbol positions**: the hidden state at position `t` is a function of the **previous hidden state `h(t-1)`** and the input at `t`.

- This is **inherently sequential**, which **prevents parallelization within a training example**.
- That matters most at **longer sequences**, because **memory limits** how many examples can be batched.
- Tricks (factorization, conditional computation) helped, but "the **fundamental constraint of sequential computation remains**."

### 2.3 Attention before this paper
- Attention was already an integral part of strong models. It lets you model dependencies **regardless of their distance** in the sequence.
- But it was almost always used **together with a recurrent network**.

### 2.4 The proposal
The **Transformer**: avoid recurrence, rely **entirely on attention** to draw global dependencies between input and output. It allows much more **parallelization** and reaches a new state of the art after as little as **twelve hours on eight P100 GPUs**.

### 2.5 Background: other attempts to reduce sequential computation
Extended Neural GPU, **ByteNet** and **ConvS2S** use **convolutions** to compute hidden states **in parallel for all positions**. But the number of operations needed to relate two distant positions **grows with distance**:

| Model | Operations to connect two positions |
|---|---|
| ConvS2S | Grows **linearly** with distance |
| ByteNet | Grows **logarithmically** |
| **Transformer** | **Constant** |

- Cost of the Transformer's constant path: "**reduced effective resolution due to averaging attention-weighted positions**." This is countered by **multi-head attention** (Section 3.2.2 of the paper).

### 2.6 Self-attention (definition)
**Self-attention** (also called **intra-attention**) relates **different positions of a single sequence** to compute a representation of that sequence. Earlier uses: reading comprehension, abstractive summarization, textual entailment, sentence representations.

### 2.7 Novelty claim
> The Transformer is "the first transduction model relying **entirely on self-attention** to compute representations of its input and output **without sequence-aligned RNNs or convolution**."

---

## 3. Pages 2-3: Model Architecture (Overall Picture)

### 3.1 Encoder-decoder structure
Most competitive models are **encoder-decoder**:
- **Encoder:** maps an input sequence of symbols `(x1, ..., xn)` to a sequence of continuous representations `z = (z1, ..., zn)`.
- **Decoder:** given `z`, produces an output sequence `(y1, ..., ym)` **one element at a time**.
- The decoder is **auto-regressive**: at each step it takes the **previously generated symbols** as extra input.

The Transformer keeps this structure but builds both halves from **stacked self-attention and point-wise fully connected layers** (Figure 1 of the paper: encoder on the left, decoder on the right).

### 3.2 Data flow in Figure 1 (step by step)

| Step | Encoder (left) | Decoder (right) |
|---|---|---|
| 1 | Inputs → **Input embedding** | Outputs (shifted right) → **Output embedding** |
| 2 | **+ Positional encoding** | **+ Positional encoding** |
| 3 | N × [Multi-head self-attention → Add & Norm → Feed-forward → Add & Norm] | N × [**Masked** multi-head self-attention → Add & Norm → **Multi-head attention over encoder output** → Add & Norm → Feed-forward → Add & Norm] |
| 4 | Output goes to every decoder layer (as keys and values) | **Linear → Softmax** → output probabilities |

---

## 4. Page 3: Encoder and Decoder Stacks (Section 3.1)

### 4.1 Encoder
- A stack of **N = 6 identical layers**.
- Each layer has **two sub-layers**:
  1. **Multi-head self-attention**
  2. A simple, **position-wise fully connected feed-forward network**
- A **residual connection** around each sub-layer, then **layer normalization**:

> **output = LayerNorm( x + Sublayer(x) )**

- To make residual additions work, **all sub-layers and embedding layers output dimension `d_model = 512`**.

### 4.2 Decoder
- Also **N = 6 identical layers**.
- Each layer has the **two encoder sub-layers plus a third**: **multi-head attention over the encoder output**.
- Same **residual connections + layer norm** around each sub-layer.
- **Masking:** the decoder's self-attention is modified so a position **cannot attend to later positions**. Combined with the output embeddings being **offset by one position**, this ensures the prediction for position `i` depends **only on known outputs at positions less than `i`**.

---

## 5. Pages 3-5: Attention (Section 3.2), the Core Idea

### 5.1 What attention does (general definition)
> An attention function maps a **query** and a set of **key-value pairs** to an **output**. Query, keys, values and output are all **vectors**. The output is a **weighted sum of the values**, where each weight comes from a **compatibility function of the query with the corresponding key**.

**Intuition (like a soft dictionary lookup):**
- **Query** = what I'm looking for.
- **Keys** = labels on each item.
- **Values** = the content of each item.
- Compare the query with every key, turn the scores into weights, and mix the values with those weights.

### 5.2 Scaled Dot-Product Attention (Section 3.2.1)
**Inputs:** queries and keys of dimension **`d_k`**, values of dimension **`d_v`**.

**Steps:**
1. Compute the **dot product** of the query with all keys.
2. **Divide by √d_k** (scaling).
3. Apply **softmax** to get weights.
4. Take the weighted sum of the values.

In matrix form (all queries at once, packed into matrices Q, K, V), **Equation (1)**:

> **Attention(Q, K, V) = softmax( Q Kᵀ / √d_k ) V**

(Figure 2, left: MatMul → Scale → Mask (optional) → SoftMax → MatMul.)

#### Tiny worked example
Let `d_k = 2`, `Q = K = [[1,0],[0,1]]` (two tokens), `V = [[1,2],[3,4]]`.

1. `Q Kᵀ = [[1,0],[0,1]]` (each token matches itself).
2. Divide by `√2 ≈ 1.414`: diagonal entries become `0.707`, off-diagonals stay `0`.
3. Softmax per row: weights are `e^0.707 / (e^0.707 + e^0) ≈ 0.670` for itself and `0.330` for the other token.
4. Output row 1 = `0.670·[1,2] + 0.330·[3,4] ≈ [1.66, 2.66]`. Output row 2 ≈ `[2.34, 3.34]`.

Each token's output is a **blend of all value vectors**, weighted by how well its query matches each key.

### 5.3 Why divide by √d_k?
- Two common attention types: **additive** (a small feed-forward network scores compatibility) and **dot-product** (multiplicative). The paper's version is identical to dot-product attention **except for the scaling factor**.
- Theoretically similar in cost, but **dot-product is much faster and more space-efficient in practice** because it uses highly optimized **matrix multiplication**.
- For **small `d_k`** both perform similarly. For **large `d_k`**, unscaled dot-product does **worse** than additive.
- **Reason (footnote 4):** if components of `q` and `k` are independent with **mean 0 and variance 1**, then `q·k = Σ q_i k_i` has **mean 0 and variance `d_k`**. So for large `d_k` the dot products get **large in magnitude**, which pushes the **softmax into regions with extremely small gradients** (it saturates).
- **Fix:** divide by `√d_k`, which brings the variance back to 1.

### 5.4 Multi-Head Attention (Section 3.2.2)
Instead of **one** attention function over `d_model`-dimensional vectors, the paper **projects queries, keys and values `h` times** with **different learned linear projections**, runs attention **in parallel** on each projected version, **concatenates** the results and **projects once more**.

> **MultiHead(Q, K, V) = Concat(head₁, ..., head_h) · Wᴼ**
> where **head_i = Attention(Q·W_i^Q, K·W_i^K, V·W_i^V)**

**Parameter shapes:**
- `W_i^Q ∈ R^(d_model × d_k)`
- `W_i^K ∈ R^(d_model × d_k)`
- `W_i^V ∈ R^(d_model × d_v)`
- `Wᴼ ∈ R^(h·d_v × d_model)`

**Values used in the paper:** **h = 8** heads, **d_k = d_v = d_model / h = 64**.

**Why multiple heads?**
- It lets the model **jointly attend to information from different representation subspaces at different positions**. A single head's averaging "inhibits this."
- Because each head uses a smaller dimension (64 instead of 512), the **total computational cost is similar to single-head attention** at full dimension.

### 5.5 Three ways attention is used in the model (Section 3.2.3)

| Where | Queries come from | Keys and values come from | Purpose |
|---|---|---|---|
| **Encoder-decoder attention** | Previous decoder layer | **Encoder output** | Every decoder position can look at **all input positions** (like classic seq2seq attention) |
| **Encoder self-attention** | Previous encoder layer | The **same** previous encoder layer | Each encoder position attends to **all** encoder positions |
| **Decoder (masked) self-attention** | Previous decoder layer | The same previous decoder layer | Each position attends to positions **up to and including itself** only |

**How masking is implemented:** inside scaled dot-product attention, **set to −∞ all softmax inputs that correspond to illegal (future) connections**. After softmax these become weight 0. This keeps the **auto-regressive property** (no leftward information flow from the future).

---

## 6. Page 5: Other Layers (Sections 3.3 and 3.4)

### 6.1 Position-wise Feed-Forward Network (FFN)
Applied to **each position separately and identically**: two linear transformations with a **ReLU** in between. **Equation (2):**

> **FFN(x) = max(0, x·W₁ + b₁)·W₂ + b₂**

- Input and output dimension: **d_model = 512**. Inner layer: **d_ff = 2048**.
- Same weights across positions, but **different parameters in each layer**.
- Equivalent to **two convolutions with kernel size 1**.

### 6.2 Embeddings and softmax
- **Learned embeddings** turn input and output tokens into vectors of dimension `d_model`.
- The usual **learned linear transformation + softmax** turns decoder output into **next-token probabilities**.
- **Weight sharing:** the **same weight matrix** is used for the two embedding layers **and** the pre-softmax linear layer (as in Press and Wolf, 2016).
- In the embedding layers, the weights are **multiplied by √d_model**.

---

## 7. Page 6: Positional Encoding (Section 3.5)

### 7.1 Why it is needed
There is **no recurrence and no convolution**, so the model has no sense of **order**. We must **inject information about the position** of tokens.

### 7.2 How it's done
Add **positional encodings** (same dimension `d_model`) to the **input embeddings** at the bottoms of the encoder and decoder stacks, so the two can be **summed**.

**Sinusoidal formulas:**

> **PE(pos, 2i) = sin( pos / 10000^(2i / d_model) )**
> **PE(pos, 2i+1) = cos( pos / 10000^(2i / d_model) )**

- `pos` = position in the sequence, `i` = dimension index.
- **Each dimension is a sinusoid.** Wavelengths form a **geometric progression from 2π to 10000·2π**.

### 7.3 Why sinusoids?
1. The authors **hypothesized** they let the model **easily learn to attend by relative position**: for any fixed offset `k`, **PE(pos+k) is a linear function of PE(pos)**.
2. They may let the model **extrapolate to sequences longer than those seen in training**.

### 7.4 Learned positional embeddings
They also tried learned ones and got **nearly identical results** (Table 3, row E). They chose sinusoids for the extrapolation reason.

---

## 8. Pages 6-7: Why Self-Attention? (Section 4)

### 8.1 Three criteria (desiderata)
Compared for a layer mapping a sequence `(x1..xn)` to `(z1..zn)` with each `x_i, z_i ∈ R^d`:
1. **Total computational complexity per layer.**
2. **Amount of computation that can be parallelized**, measured by the **minimum number of sequential operations**.
3. **Path length between long-range dependencies.** Shorter paths between any pair of positions make long-range dependencies **easier to learn**.

### 8.2 Table 1: layer types compared
(`n` = sequence length, `d` = representation dimension, `k` = convolution kernel size, `r` = neighbourhood size in restricted self-attention)

| Layer type | Complexity per layer | Sequential operations | Maximum path length |
|---|---|---|---|
| **Self-attention** | O(n² · d) | **O(1)** | **O(1)** |
| Recurrent | O(n · d²) | O(n) | O(n) |
| Convolutional | O(k · n · d²) | O(1) | O(log_k n) |
| Self-attention (restricted) | O(r · n · d) | O(1) | O(n / r) |

### 8.3 Reading the table
- **Self-attention** connects **all positions in a constant number of sequential operations** and has **path length 1** between any two positions. Recurrent layers need **O(n)** sequential steps.
- **Cost trade-off:** self-attention is **faster than recurrent layers when `n < d`**, which is typical for sentence representations (word-piece and byte-pair encodings).
- For **very long sequences**, **restricted self-attention** (only a neighbourhood of size `r`) cuts cost but raises path length to **O(n/r)**. The authors planned to investigate this.
- **Convolutions:** a single layer with kernel `k < n` does **not** connect all pairs. Doing so needs **O(n/k)** layers (contiguous kernels) or **O(log_k n)** (dilated convolutions), lengthening paths. Convolutions are generally **more expensive than recurrent layers by a factor of k**. **Separable convolutions** reduce complexity to **O(k·n·d + n·d²)**, which, even with `k = n`, equals the combination of a **self-attention layer + a point-wise feed-forward layer**, the approach used in the Transformer.

### 8.4 Side benefit: interpretability
Attention distributions can be inspected. Individual heads "clearly learn to perform different tasks," and many show behaviour related to the **syntactic and semantic structure** of sentences (see the appendix figures, Section 13 below).

---

## 9. Pages 7-8: Training (Section 5)

### 9.1 Data and batching
| | English-German | English-French |
|---|---|---|
| Dataset | WMT 2014 EN-DE, about **4.5 million** sentence pairs | WMT 2014 EN-FR, **36 million** sentences |
| Tokenization | **Byte-pair encoding (BPE)**, shared vocabulary of about **37,000** tokens | **Word-piece**, **32,000** vocabulary |

- Sentence pairs were **batched by approximate sequence length**. Each batch had about **25,000 source tokens and 25,000 target tokens**.

### 9.2 Hardware and schedule
- One machine, **8 NVIDIA P100 GPUs**.
- **Base models:** about **0.4 s per step**, **100,000 steps ≈ 12 hours**.
- **Big models:** **1.0 s per step**, **300,000 steps ≈ 3.5 days**.

### 9.3 Optimizer: Adam with a warm-up schedule
- **Adam** with **β₁ = 0.9, β₂ = 0.98, ε = 10⁻⁹**.
- **Learning rate formula (Equation 3):**

> **lrate = d_model^(−0.5) · min( step_num^(−0.5), step_num · warmup_steps^(−1.5) )**

- Meaning: **increase linearly** for the first `warmup_steps`, then **decrease proportionally to the inverse square root of the step number**.
- **warmup_steps = 4000**.

### 9.4 Regularization
1. **Residual dropout:** applied to the **output of each sub-layer** (before the residual add and norm) and to the **sums of embeddings + positional encodings**. Base model: **P_drop = 0.1**.
2. **Label smoothing:** **ε_ls = 0.1**. It **hurts perplexity** (the model learns to be less sure) but **improves accuracy and BLEU**.
*Note:* the paper says "three types of regularization" but only describes two headings (residual dropout, which also covers dropout on the embedding + position sums, and label smoothing). Treat these as the ones the paper actually documents.

---

## 10. Pages 8-9: Results (Section 6)

### 10.1 Machine translation (Table 2)

| Model | BLEU EN-DE | BLEU EN-FR | Training cost (FLOPs) EN-DE | Training cost (FLOPs) EN-FR |
|---|---|---|---|---|
| ByteNet | 23.75 | | | |
| Deep-Att + PosUnk | | 39.2 | | 1.0·10²⁰ |
| GNMT + RL | 24.6 | 39.92 | 2.3·10¹⁹ | 1.4·10²⁰ |
| ConvS2S | 25.16 | 40.46 | 9.6·10¹⁸ | 1.5·10²⁰ |
| MoE | 26.03 | 40.56 | 2.0·10¹⁹ | 1.2·10²⁰ |
| Deep-Att + PosUnk Ensemble | | 40.4 | | 8.0·10²⁰ |
| GNMT + RL Ensemble | 26.30 | 41.16 | 1.8·10²⁰ | 1.1·10²¹ |
| ConvS2S Ensemble | 26.36 | 41.29 | 7.7·10¹⁹ | 1.2·10²¹ |
| **Transformer (base)** | **27.3** | **38.1** | **3.3·10¹⁸** | |
| **Transformer (big)** | **28.4** | **41.8** | **2.3·10¹⁹** | |

(Training cost for the Transformer is listed once in the table; it applies to both language pairs, as the same training setup was used.)

**Key takeaways:**
- **EN-DE:** the big model beats the best earlier results, **including ensembles, by more than 2.0 BLEU**, with **3.5 days on 8 P100s**. Even the **base model** beats all earlier models and ensembles at a **fraction of the cost**.
- **EN-FR:** the big model beats all earlier **single** models at **less than 1/4 the training cost** of the previous best. (It used dropout **0.1** instead of 0.3 for this task.)

**FLOPs estimate method:** training time × number of GPUs × estimated sustained single-precision throughput per GPU (2.8, 3.7, 6.0 and 9.5 TFLOPS for K80, K40, M40, P100).
*Sanity check:* base model ≈ 12 h × 3600 × 8 GPUs × 9.5 TFLOPS ≈ **3.3 × 10¹⁸ FLOPs** ✓.

### 10.2 Inference settings
- **Checkpoint averaging:** base models average the **last 5 checkpoints** (written every 10 minutes); big models average the **last 20**.
- **Beam search** with **beam size 4** and **length penalty α = 0.6**.
- **Maximum output length = input length + 50**, stopping early when possible.

### 10.3 Model variations (Table 3), English-German dev set (newstest2013)
Unlisted values match the base model. PPL is **per word-piece** (don't compare with per-word perplexities).

**Base:** N=6, d_model=512, d_ff=2048, h=8, d_k=d_v=64, P_drop=0.1, ε_ls=0.1, 100K steps → **PPL 4.92, BLEU 25.8, 65M parameters**.

| Group | Variation | PPL | BLEU | Params (M) |
|---|---|---|---|---|
| **(A) heads** (compute held constant) | h=1, d_k=d_v=512 | 5.29 | 24.9 | |
| | h=4, d_k=128 | 5.00 | 25.5 | |
| | h=16, d_k=32 | 4.91 | 25.8 | |
| | h=32, d_k=16 | 5.01 | 25.4 | |
| **(B) key size d_k** | d_k=16 | 5.16 | 25.1 | 58 |
| | d_k=32 | 5.01 | 25.4 | 60 |
| **(C) model size** | N=2 | 6.11 | 23.7 | 36 |
| | N=4 | 5.19 | 25.3 | 50 |
| | N=8 | 4.88 | 25.5 | 80 |
| | d_model=256 (d_k=d_v=32) | 5.75 | 24.5 | 28 |
| | d_model=1024 (d_k=d_v=128) | 4.66 | 26.0 | 168 |
| | d_ff=1024 | 5.12 | 25.4 | 53 |
| | d_ff=4096 | 4.75 | 26.2 | 90 |
| **(D) regularization** | P_drop=0.0 | 5.77 | 24.6 | |
| | P_drop=0.2 | 4.95 | 25.5 | |
| | ε_ls=0.0 | 4.67 | 25.3 | |
| | ε_ls=0.2 | 5.47 | 25.7 | |
| **(E) positions** | Learned embeddings instead of sinusoids | 4.92 | 25.7 | |
| **Big** | N=6, d_model=1024, d_ff=4096, h=16, P_drop=0.3, 300K steps | 4.33 | 26.4 | 213 |

*(The column values for (C) and (D) were laid out in a way that lost their labels in the PDF text extraction. They are filled in here from the paper's discussion of those rows; check against the original table if you need exact placement.)*

**What the ablations show:**
1. **(A) Heads:** single-head is **0.9 BLEU worse** than the best setting, and **too many heads** also hurts.
2. **(B) Smaller `d_k` hurts**, which suggests compatibility is hard to judge and that a **more sophisticated compatibility function than dot product** might help.
3. **(C)** Bigger models are better (as expected).
4. **(D)** **Dropout is very helpful** against overfitting.
5. **(E)** Learned vs sinusoidal positions: **nearly identical**.

### 10.4 English constituency parsing (Table 4)
**Why this task:** the output has **strong structural constraints** and is **longer than the input**; RNN seq2seq models had not reached state of the art in **small-data** settings.

**Setup:** a **4-layer Transformer, d_model = 1024**, trained on **WSJ** (about **40K sentences**) and in a **semi-supervised** setting (about **17M sentences**). Vocabulary: **16K** (WSJ only), **32K** (semi-supervised). Only a **small number of experiments** to tune dropout, learning rate and beam size; everything else was copied from the English-German base model. At inference: max length = input + 300, **beam size 21, α = 0.3**.

| Parser | Training | WSJ 23 F1 |
|---|---|---|
| Vinyals & Kaiser et al. (2014) | WSJ only, discriminative | 88.3 |
| Petrov et al. (2006) | WSJ only, discriminative | 90.4 |
| Zhu et al. (2013) | WSJ only, discriminative | 90.4 |
| Dyer et al. (2016) | WSJ only, discriminative | 91.7 |
| **Transformer (4 layers)** | **WSJ only, discriminative** | **91.3** |
| Zhu et al. (2013) | semi-supervised | 91.3 |
| Huang & Harper (2009) | semi-supervised | 91.3 |
| McClosky et al. (2006) | semi-supervised | 92.1 |
| Vinyals & Kaiser et al. (2014) | semi-supervised | 92.1 |
| **Transformer (4 layers)** | **semi-supervised** | **92.7** |
| Luong et al. (2015) | multi-task | 93.0 |
| Dyer et al. (2016) | generative | 93.3 |

**Takeaway:** despite almost no task-specific tuning, the Transformer beats everything except the **Recurrent Neural Network Grammar** (Dyer et al., 2016). Unlike RNN seq2seq models, it **beats the Berkeley Parser even with only the 40K WSJ sentences**.

---

## 11. Page 10: Conclusion (Section 7)

- The Transformer is **"the first sequence transduction model based entirely on attention,"** replacing recurrent layers in encoder-decoder models with **multi-headed self-attention**.
- It **trains significantly faster** than recurrent or convolutional architectures for translation, and sets a **new state of the art** on both WMT 2014 tasks (on EN-DE even beating all reported ensembles).
- **Future plans:**
  - Apply attention models to **other tasks**.
  - Extend to **other modalities (images, audio, video)** and study **local, restricted attention** to handle large inputs and outputs.
  - Make **generation less sequential**.

---

## 12. Quick Revision Sheet

### 12.1 Architecture at a glance

| Component | Setting (base model) |
|---|---|
| Layers (encoder / decoder) | N = 6 each |
| d_model | 512 |
| d_ff (inner feed-forward) | 2048 |
| Heads h | 8 |
| d_k = d_v | 64 |
| Dropout | 0.1 |
| Label smoothing | 0.1 |
| Parameters | about 65M (base), about 213M (big) |
| Big model | d_model 1024, d_ff 4096, h = 16, dropout 0.3 |
| Optimizer | Adam (β₁ 0.9, β₂ 0.98, ε 10⁻⁹), warm-up 4000 steps |
| Positions | Sinusoidal (fixed) |
| Sub-layer wrapper | LayerNorm(x + Sublayer(x)) |

### 12.2 Key terms

| Term | Meaning |
|---|---|
| **Sequence transduction** | Mapping one sequence to another (for example translation) |
| **Encoder / decoder** | Reads the input / generates the output |
| **Auto-regressive** | Each output depends on previously generated outputs |
| **Query, key, value** | Vectors in attention: what to look for, what to match, what to retrieve |
| **Self-attention** | Attention between positions of the same sequence |
| **Scaled dot-product** | softmax(QKᵀ/√d_k)V |
| **Multi-head attention** | Several attentions in parallel on projected subspaces, concatenated |
| **Masking** | Setting illegal (future) scores to −∞ before softmax |
| **Positional encoding** | Sine/cosine vectors added to embeddings to inject order |
| **Residual connection** | Adding the input to the sub-layer output (x + Sublayer(x)) |
| **Layer normalization** | Normalizing across the feature dimension |
| **Position-wise FFN** | The same two-layer MLP applied at every position |
| **BLEU** | Translation quality score (higher is better) |
| **Label smoothing** | Softening the target distribution to reduce over-confidence |
| **Beam search** | Keeping the top-k partial outputs while decoding |
| **Checkpoint averaging** | Averaging weights from the last several checkpoints |

### 12.3 Why the Transformer wins (the paper's argument)
1. **Parallelism:** O(1) sequential operations per layer (vs O(n) for RNNs).
2. **Short paths:** any two positions are connected in 1 step (path length O(1)).
3. **Cost:** O(n²·d) is cheaper than recurrent O(n·d²) **when n < d**.
4. **Quality:** better BLEU at a fraction of the training cost.
5. **Bonus:** attention heads are interpretable.

### 12.4 Limitation to remember
Self-attention costs **O(n²)** in sequence length. For very long sequences the paper suggests **restricted (local) attention**, and this became a major research direction afterwards.

### 12.5 Five big ideas of the paper
1. **Replace recurrence with attention**, so all positions are processed in parallel.
2. **Scaled dot-product attention:** softmax(QKᵀ/√d_k)V, with scaling to keep softmax gradients healthy.
3. **Multi-head attention:** several subspace views at similar total cost.
4. **Positional encodings** supply order information since the model has no recurrence or convolution.
5. **Stacked blocks** of (attention + feed-forward) with **residual connections and layer norm**, and a **masked decoder** to keep generation auto-regressive.

---

## 13. Appendix Figures: Attention Visualizations (Pages 13-15)

All from the **encoder self-attention, layer 5 of 6**.

| Figure | What it shows |
|---|---|
| **Fig. 3** | **Long-distance dependency.** For the word "**making**", many heads attend to "**more**" and "**difficult**", completing the phrase "making...more difficult". |
| **Fig. 4** | **Anaphora resolution.** Two heads (5 and 6) seem to resolve what "**its**" refers to; attention from "its" is **very sharp**, pointing to "**Law**" (and "application"). |
| **Fig. 5** | **Structure-related behaviour.** Two different heads clearly do **different tasks** related to sentence structure. |

**Takeaway:** different heads specialize, which supports the claim that multi-head attention captures different relationships.

---

## 14. Self-Test Questions

1. What two limitations of RNNs motivated the Transformer?
2. What does "sequence transduction" mean?
3. Describe the roles of queries, keys and values in attention.
4. Write the scaled dot-product attention formula and explain the √d_k.
5. If q and k have independent entries with mean 0 and variance 1, what are the mean and variance of q·k?
6. Why does the paper use multi-head attention instead of a single head? What are h, d_k and d_v?
7. Name the three uses of multi-head attention in the model and where Q, K and V come from in each.
8. How does the decoder prevent a position from seeing future tokens?
9. What is the sublayer wrapper formula?
10. What are the sizes d_model and d_ff in the base model?
11. Why are positional encodings needed, and what formulas are used?
12. Why did the authors choose sinusoidal over learned positional embeddings?
13. Compare self-attention, recurrent and convolutional layers on complexity, sequential operations and path length.
14. When is self-attention cheaper than a recurrent layer?
15. What learning-rate schedule is used? Write Equation 3 in words.
16. What does label smoothing do to perplexity and BLEU?
17. How long did the base and big models train, and on what hardware?
18. What BLEU scores did the big model get on EN-DE and EN-FR?
19. According to Table 3, what happens with one head, with too many heads, and with smaller d_k?
20. How did the Transformer do on parsing, and what is notable about the WSJ-only result?

<details>
<summary>Answers</summary>

1. Computation is sequential along positions (no parallelism within a training example, which hurts for long sequences) and long-range dependencies need long paths (O(n)).
2. Converting one sequence into another, for example translating a sentence.
3. The query is what you are looking for; keys are matched against the query to produce weights; values are the content that is averaged with those weights.
4. Attention(Q,K,V) = softmax(QKᵀ/√d_k)V. Dividing by √d_k stops large dot products (variance d_k) from pushing softmax into regions with tiny gradients.
5. Mean 0 and variance d_k.
6. Multi-head lets the model attend to information from different representation subspaces at different positions; a single head's averaging inhibits this. h = 8, d_k = d_v = 64 (= d_model/h).
7. Encoder-decoder attention (Q from the decoder, K and V from the encoder output); encoder self-attention (Q, K, V all from the previous encoder layer); masked decoder self-attention (Q, K, V all from the previous decoder layer, with future positions masked).
8. By masking: setting the softmax inputs for illegal (future) connections to −∞, together with shifting the output embeddings right by one position.
9. LayerNorm(x + Sublayer(x)).
10. d_model = 512, d_ff = 2048.
11. The model has no recurrence or convolution, so it needs position information. PE(pos,2i) = sin(pos/10000^(2i/d_model)), PE(pos,2i+1) = cos(pos/10000^(2i/d_model)).
12. Results were nearly identical, and sinusoids may let the model extrapolate to longer sequences than seen in training (and make relative offsets a linear function).
13. Self-attention: O(n²·d), O(1), O(1). Recurrent: O(n·d²), O(n), O(n). Convolutional: O(k·n·d²), O(1), O(log_k n).
14. When the sequence length n is smaller than the representation dimension d.
15. Learning rate = d_model^(−0.5) times the smaller of step^(−0.5) and step × warmup^(−1.5): linear warm-up for 4000 steps, then decay with the inverse square root of the step.
16. It hurts perplexity but improves accuracy and BLEU.
17. Base: 100K steps, about 12 hours; big: 300K steps, about 3.5 days; on one machine with 8 NVIDIA P100 GPUs.
18. 28.4 (EN-DE) and 41.8 (EN-FR) per the abstract and Table 2 (the text in Section 6.1 says 41.0, an inconsistency).
19. One head is 0.9 BLEU worse than the best; too many heads also lowers quality; smaller d_k hurts quality.
20. 91.3 F1 (WSJ only) and 92.7 (semi-supervised), better than all earlier models except the RNN Grammar; it beats the Berkeley Parser even when trained only on the 40K WSJ sentences.

</details>

---

## 15. Implement It Yourself (Modern PyTorch)

A compact version of the paper's key pieces. You said you wanted to reimplement a small idea, so start with attention and the positional encoding.

```python
import math
import torch
import torch.nn as nn
import torch.nn.functional as F

# ---- 1. Scaled dot-product attention (Equation 1) ----
def scaled_dot_product_attention(Q, K, V, mask=None):
    d_k = Q.size(-1)
    scores = Q @ K.transpose(-2, -1) / math.sqrt(d_k)       # (..., n_q, n_k)
    if mask is not None:
        scores = scores.masked_fill(mask == 0, float("-inf"))  # block illegal positions
    weights = F.softmax(scores, dim=-1)
    return weights @ V, weights

# check against the worked example in these notes
Q = K = torch.tensor([[1., 0.], [0., 1.]])
V = torch.tensor([[1., 2.], [3., 4.]])
out, w = scaled_dot_product_attention(Q, K, V)
print(w)      # ~[[0.670, 0.330], [0.330, 0.670]]
print(out)    # ~[[1.66, 2.66], [2.34, 3.34]]

# ---- 2. Multi-head attention ----
class MultiHeadAttention(nn.Module):
    def __init__(self, d_model=512, h=8):
        super().__init__()
        assert d_model % h == 0
        self.h, self.d_k = h, d_model // h
        self.W_q = nn.Linear(d_model, d_model)   # all h projections packed together
        self.W_k = nn.Linear(d_model, d_model)
        self.W_v = nn.Linear(d_model, d_model)
        self.W_o = nn.Linear(d_model, d_model)

    def forward(self, q, k, v, mask=None):
        B = q.size(0)
        def split(x, W):                          # (B, n, d_model) -> (B, h, n, d_k)
            return W(x).view(B, -1, self.h, self.d_k).transpose(1, 2)
        Q, K, V = split(q, self.W_q), split(k, self.W_k), split(v, self.W_v)
        out, _ = scaled_dot_product_attention(Q, K, V, mask)
        out = out.transpose(1, 2).contiguous().view(B, -1, self.h * self.d_k)
        return self.W_o(out)

# ---- 3. Sinusoidal positional encoding (Section 3.5) ----
def positional_encoding(max_len, d_model):
    pe = torch.zeros(max_len, d_model)
    pos = torch.arange(max_len).unsqueeze(1)                        # (max_len, 1)
    div = torch.exp(torch.arange(0, d_model, 2) * (-math.log(10000.0) / d_model))
    pe[:, 0::2] = torch.sin(pos * div)                              # even dims
    pe[:, 1::2] = torch.cos(pos * div)                              # odd dims
    return pe

# ---- 4. Causal (look-ahead) mask for the decoder ----
def causal_mask(n):
    return torch.tril(torch.ones(n, n)).bool()                      # True = allowed

# ---- 5. One encoder layer: LayerNorm(x + Sublayer(x)) ----
class EncoderLayer(nn.Module):
    def __init__(self, d_model=512, h=8, d_ff=2048, p=0.1):
        super().__init__()
        self.attn = MultiHeadAttention(d_model, h)
        self.ff = nn.Sequential(nn.Linear(d_model, d_ff), nn.ReLU(), nn.Linear(d_ff, d_model))
        self.norm1, self.norm2 = nn.LayerNorm(d_model), nn.LayerNorm(d_model)
        self.drop = nn.Dropout(p)

    def forward(self, x, mask=None):
        x = self.norm1(x + self.drop(self.attn(x, x, x, mask)))
        return self.norm2(x + self.drop(self.ff(x)))

x = torch.randn(2, 10, 512) + positional_encoding(10, 512)          # batch of 2, 10 tokens
print(EncoderLayer()(x).shape)                                       # torch.Size([2, 10, 512])

# ---- 6. Learning-rate schedule (Equation 3) ----
def lrate(step, d_model=512, warmup=4000):
    step = max(step, 1)
    return d_model ** -0.5 * min(step ** -0.5, step * warmup ** -1.5)

print(lrate(1), lrate(4000), lrate(100000))   # rises until 4000, then decays
```

**Suggested exercises:**
1. Plot `positional_encoding(100, 64)` as an image and see the wave patterns at different frequencies.
2. Remove the `/ math.sqrt(d_k)` and compare the softmax weights for `d_k = 512` with random Q and K. You should see weights collapse to near one-hot.
3. Use `causal_mask` and confirm the attention weight matrix is lower-triangular.
4. Stack six `EncoderLayer`s, add an embedding layer and train on a tiny toy task (for example, reversing a sequence of digits).

---

## 16. Reading Order for Your Papers

| Order | Paper | You learn |
|---|---|---|
| 1 | NumPy array (2011) | How arrays work in memory |
| 2 | Array programming with NumPy (2020) | NumPy's role and the array-protocol ecosystem |
| 3 | SciPy 1.0 (2020) | The algorithm layer |
| 4 | pandas (2010) | Labelled tables and time series |
| 5 | Jupyter (2016) | Interactive, reproducible notebooks |
| 6 | **Attention Is All You Need (2017)** | **The Transformer: the architecture behind modern deep learning** |

**Natural next papers:** the PyTorch paper (how such models are built and trained in Python), then the Hugging Face Transformers library paper (using pretrained Transformers).

---

*Notes prepared from "Attention Is All You Need" (Vaswani et al., NIPS 2017, arXiv:1706.03762v7). Google grants permission to reproduce the paper's tables and figures solely for journalistic or scholarly works with proper attribution. Section 15's code is my own illustration of the paper's equations, not code from the paper.*
