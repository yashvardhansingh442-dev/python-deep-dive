# Transformers: State-of-the-Art Natural Language Processing (Hugging Face): Detailed Notes

**Authors:** Thomas Wolf, Lysandre Debut, Victor Sanh, Julien Chaumond, Clement Delangue, Anthony Moi, Pierric Cistac, Tim Rault, Rémi Louf, Morgan Funtowicz, Joe Davison, Sam Shleifer, Patrick von Platen, Clara Ma, Yacine Jernite, Julien Plu, Canwen Xu, Teven Le Scao, Sylvain Gugger, Mariama Drame, Quentin Lhoest, Alexander M. Rush (Hugging Face, Brooklyn, USA)
**Published in:** Proceedings of the 2020 Conference on Empirical Methods in Natural Language Processing (EMNLP), **System Demonstrations**, pp. 38-45, November 16-20, 2020
**Code:** github.com/huggingface/transformers (Apache 2.0 license). Docs: huggingface.co/transformers (now huggingface.co/docs/transformers).

**Where it fits in your reading list:** This is item 14 from my first list. It comes right after **Attention Is All You Need** (the architecture) and **PyTorch 2** (making models fast): this is the library that lets you **use** Transformers in a few lines of code and **share** pretrained models. It is a **systems/software demonstration paper**, so it is short (8 pages including references) and practical.

---

## 0. One-Paragraph Summary

Recent NLP progress comes from two things: the **Transformer architecture** and **pretraining** (training a big model on lots of generic text, then adapting it to specific tasks). The **Transformers** library, from Hugging Face, brings both to the wider community. It provides **carefully engineered implementations** of many Transformer models under **one unified API**, and a **Model Hub** of pretrained models contributed by the community. Every model is built from **three blocks: a tokenizer, a transformer and a head**. The library is meant to be **extensible for researchers, simple for practitioners and fast and robust in industry**, with deployment paths for PyTorch, TensorFlow, TorchScript, ONNX and mobile (CoreML).

---

## 1. Page 1: Abstract and Introduction

### 1.1 The abstract in plain words
- Progress in NLP is driven by **model architecture** and **model pretraining**.
- Transformer architectures allow **higher-capacity models**; pretraining makes it possible to **use that capacity** for many tasks.
- **Transformers** = open-source library to **open up these advances to the wider ML community**.
- It contains "carefully engineered state-of-the-art Transformer architectures under a **unified API**."
- Backed by "a **curated collection of pretrained models** made by and available for the community."
- Design goals: **extensible by researchers, simple for practitioners, and fast and robust in industrial deployments**.

### 1.2 Why the Transformer dominates NLP (from the introduction)
- It "has rapidly become the **dominant architecture** for natural language processing", beating CNNs and RNNs on both **understanding** and **generation** tasks.
- Three strengths: it **scales with training data and model size**, allows **efficient parallel training**, and **captures long-range sequence features**.

### 1.3 Pretraining
- **Idea:** train on **generic corpora**, then **adapt easily to specific tasks** with strong performance.
- Cited milestones: CoVe (McCann et al., 2017), ULMFiT (Howard and Ruder, 2018), ELMo (Peters et al., 2018), BERT (Devlin et al., 2018).
- The Transformer is "particularly conducive to pretraining on large text corpora", giving gains on:

| Task | Example cited |
|---|---|
| Text classification | XLNet |
| Language understanding | RoBERTa; GLUE and SuperGLUE benchmarks |
| Machine translation | XLM (Lample and Conneau) |
| Coreference resolution | SpanBERT |
| Commonsense inference | COMET |
| Summarization | BART |

### 1.4 The practical challenges (why a library is needed)
- Transformers are everywhere, so we need **systems to train, analyze, scale and augment** them on many platforms.
- Pretraining being universal creates a need to **distribute, fine-tune, deploy and compress** the core pretrained models.

### 1.5 The library's philosophy
> Support "**industrial-strength implementations of popular model variants that are easy to read, extend, and deploy**."

- On that foundation, a **centralized Model Hub** lets users **compare different models with the same minimal API** and experiment with shared models on many tasks.
- Maintained by Hugging Face engineers and researchers with a community of **over 400 external contributors**.

---

## 2. Page 2: Related Work

### 2.1 Where the library's ideas came from

| Source | What was borrowed |
|---|---|
| **tensor2tensor** (Vaswani et al., 2018) and **original BERT code** (both Google Research) | The overall **structure** of Transformers |
| **AllenNLP** (Gardner et al., 2018) | The idea of **easy caching for pretrained models** |

### 2.2 Related systems
- **Neural translation and language modeling systems:** Fairseq, OpenNMT, Texar, Megatron-LM, Marian NMT.
- Transformers **adds user-facing features**: easy **downloading, caching and fine-tuning** of models and a **seamless transition to production**.
- It keeps some compatibility, for example a **tool to run inference with models from Marian NMT and Google's BERT**.

### 2.3 General-purpose NLP libraries
- **Older:** **NLTK** and **Stanford CoreNLP** collect many approaches in one package.
- **Newer, ML-focused:** **spaCy, AllenNLP, flair, Stanza**.
- Transformers provides similar functionality, and **each of those libraries now uses Transformers and its model hub as a low-level framework**.

### 2.4 Compared with model hubs (Torch Hub, TensorFlow Hub)
- Those hubs collect **framework-specific** model parameters.
- Transformers is **domain-specific (NLP Transformers)**, so the system can provide **automatic support for model analysis, usage, deployment, benchmarking and easy replicability**.

---

## 3. Pages 2-4: Library Design

### 3.1 The pipeline view
The library mirrors the standard NLP ML pipeline: **process data → apply a model → make predictions.** (The paper focuses on the **core modeling specifications**; training tools are described in the docs.)

### 3.2 The three building blocks (Figure 2, right)

| Block | What it does | Input → output |
|---|---|---|
| **(a) Tokenizer** | Converts raw text into **sparse index encodings** | text → token IDs |
| **(b) Transformer** | Turns indices into **contextual embeddings** | IDs → one vector per token, depending on context |
| **(c) Head** | Uses the contextual embeddings to make a **task-specific prediction** | vectors → label, span, next token, and so on |

> "Most user needs can be addressed with these three components."

*Simple analogy:* The tokenizer is a translator from words to numbers, the transformer is the "understanding brain" that reads those numbers in context, and the head is a small "answer sheet" tailored to the question you want answered (sentiment? entity labels? next word?). You can swap the answer sheet and keep the brain.

**Pretraining and fine-tuning in this picture:** a model is **pretrained with a fixed head** and can then be **fine-tuned with alternate heads** for different tasks.

### 3.3 Transformers: the architectures (Figure 2, left)

| Family | Idea | Models |
|---|---|---|
| **Masked** `[x₁:N∖n ⇒ xₙ]` | Predict a hidden word using the words around it (both sides) | **BERT**, **RoBERTa** |
| **Autoregressive** `[x₁:n−1 ⇒ xₙ]` | Predict the next word from the previous words | **GPT / GPT-2**, **Transformer-XL**, **XLNet** |
| **Seq-to-Seq** `[∼x₁:N ⇒ x₁:N]` | Read a (possibly corrupted) input sequence and produce an output sequence | **BART**, **T5**, **MarianMT** |
| **Specialty: Multimodal** | Text plus images | **MMBT** |
| **Specialty: Long-distance** | Handle long inputs | **Reformer**, **Longformer** |
| **Specialty: Efficient** | Smaller or faster | **ALBERT**, **ELECTRA**, **DistilBERT** |
| **Specialty: Multilingual** | Many languages | **XLM / XLM-RoBERTa** |

- All share the **same multi-headed attention core** (see the Transformer paper), but differ in **positional representations, masking, padding and the use of a sequence-to-sequence design**.
- They target **understanding, generation and conditional generation**, plus special uses like **fast inference** or **multilingual** applications.

### 3.4 How models are organized in code
- All models follow the **same hierarchy of abstraction**: a **base class** implements the model's **computation graph**, from the **encoding (projection on the embedding matrix)** through the **self-attention layers** to the **final hidden states**.
- The base class is **specific to each model** and **closely follows the original implementation**, so users can **dissect the inner workings** easily. In most cases **each model is implemented in a single file**, which makes it easy to extend.
- Wherever possible, different architectures **follow the same API** so users can switch models easily.
- **`Auto` classes** (for example `AutoTokenizer`, `AutoModel`) give a unified API for **very fast switching between models and even between frameworks**. They **automatically instantiate the right class** from the configuration of the chosen pretrained model.

### 3.5 Tokenizers
"A critical NLP-specific aspect of the library": each model needs its **own tokenizer**.

- Tokenizer classes inherit from a **common base class**. They can be **instantiated from a pretrained model** or **configured manually**.
- They store the **vocabulary (token-to-index map)** and handle **encoding and decoding** with the model's own tokenization process.
- Users can **add token mappings, add special tokens** (classification or separation tokens) or **resize the vocabulary**.
- Extra features: **token type indices** (for sequence classification) and **maximum-length truncation that accounts for model-specific special tokens** (most pretrained Transformers have a maximum sequence length).
- **Speed:** Python tokenization is "often undesirably slow" for huge datasets, so the library switched by default to a highly optimized **Rust** tokenization library, **`tokenizers`**, used in both training and deployment.

**Tokenizer types (Figure 2, bottom):**

| Tokenizer | Example use |
|---|---|
| Character-level BPE | NMT, GPT |
| **Byte-level BPE** | GPT-2 |
| **WordPiece** | BERT |
| **SentencePiece** | XLNet |
| Unigram | Language models |
| Character | Reformer |
| Custom | Bio-Chem |

- They differ in small details but **must be in sync with pretraining**: you cannot use BERT's tokenizer with GPT-2's weights.
- (BPE = byte-pair encoding, the subword scheme also used in the Transformer paper.)

### 3.6 Heads
- Each Transformer can be paired with one of several **ready-implemented heads**. A head is an **additional wrapper class** on top of the base class that adds **a specific output layer and an optional loss function** on top of the contextual embeddings.
- **Naming pattern:** `XXXForSequenceClassification`, where `XXX` is the model name (for example `BertForSequenceClassification`). They can be used for **adaptation (fine-tuning) or pretraining**.
- Some heads, such as **conditional generation**, support extras like **sampling and beam search**.
- For pretrained models, the library releases **the heads used to pretrain the model**. Example: for BERT, the **language modeling** and **next sentence prediction** heads, enabling adaptation with the pretraining objectives. Users can also **reuse the same core Transformer parameters with other heads** for fine-tuning.
- The library ships **example scripts** showing each head on real problems.

**Table of heads (Figure 2, top):**

| Head | Input → Output | Tasks | Example datasets |
|---|---|---|---|
| **Language Modeling** | `x₁:n−1` → `xₙ ∈ V` | Generation | WikiText-103 |
| **Sequence Classification** | `x₁:N` → `y ∈ C` | Classification, sentiment analysis | GLUE, SST, MNLI |
| **Question Answering** | `x₁:M, x_M:N` → `y` span `[1:N]` | QA, reading comprehension | SQuAD, Natural Questions |
| **Token Classification** | `x₁:N` → `y₁:N ∈ C^N` | NER, tagging | OntoNotes, WNUT |
| **Multiple Choice** | `x₁:N, 𝒳` → `y ∈ 𝒳` | Text selection | SWAG, ARC |
| **Masked LM** | `x₁:N∖n` → `xₙ ∈ V` | Pretraining | Wikitext, C4 |
| **Conditional Generation** | `x₁:N` → `y₁:M ∈ V^M` | Translation, summarization | WMT, IWSLT, CNN/DM, XSum |

(Notation: `V` = vocabulary, `C` = a set of classes, `N` = sequence length, `𝒳` = a set of candidate choices.)

**Reading the table with examples:**
- *Sequence classification:* one label for the whole text (positive or negative review).
- *Token classification:* one label per token (which words are names of people or places?).
- *Question answering:* given a question and a passage, output the **start and end** of the answer **span** in the passage.
- *Multiple choice:* score several candidate answers and pick one.
- *Masked LM:* predict a hidden word; the pretraining task for BERT-style models.
- *Conditional generation:* produce a new sequence conditioned on the input (translate, summarize).

---

## 4. Pages 4-6: Community Model Hub

### 4.1 Purpose
- Transformers aims to make **using and distributing pretrained models** easy. This is "inherently a community process; **a single pretraining run facilitates fine-tuning on many specific tasks**."
- At the time of writing the hub contained **2,097 user models**, pretrained and fine-tuned, from across the community.
- **Figure 1** shows **average daily unique downloads** of the most downloaded pretrained models, **Oct 2019 to May 2020**: downloads rose to roughly 30,000+ a day in total. BERT and GPT-2 stay popular; specialized models (for example **DistilBERT**, which was **developed for the library**) are widely downloaded. The listed models include `bert-base-uncased`, `bert-base-cased`, `gpt2`, `roberta-base`, `distilbert-base-uncased`, `bert-base-multilingual-cased`, `bert-large-uncased`, `roberta-large`, `xlnet-base-cased` and `openai-gpt`.

### 4.2 How to upload and use models
- **Uploading:** sign up for an account and use a **command-line interface** to produce an **archive consisting of a tokenizer, transformer and head**. The model may be trained with the library or **converted from a checkpoint** of other tools.
- Each model gets a **canonical name**; users can **download, cache and run** it for fine-tuning or inference in **two lines of code**. The paper's example (FlauBERT, a French BERT):

```python
tknzr = AutoTokenizer.from_pretrained("flaubert/flaubert_base_uncased")
model = AutoModel.from_pretrained("flaubert/flaubert_base_uncased")
```

### 4.3 Model pages and model cards
- On upload, a model automatically gets a **landing page** with its core properties, architecture and use cases.
- Optional **model card** (Mitchell et al., 2018): training properties, a **citation**, **datasets used in pretraining**, and **caveats about known biases** in the model and its predictions. (Figure 3, left: the SciBERT page.)
- Because the hub is **specific to Transformer models**, each upload includes **structural metadata**, so the page can offer **live inference** (type text, a full version of the model runs on the fly; Figure 3, right shows **BART** summarization) plus links to **benchmarking and visualization** tools such as **exBERT**.

### 4.4 Three community case studies
They follow the **architect / trainer / end-user** distinction of Strobelt et al. (2017).

| Case | Who | What happened |
|---|---|---|
| **1. Model architects** | **AllenAI** (Allen Institute for AI) | Built **SciBERT**, a masked language model for **scientific/biomedical text**, with state-of-the-art results on that text. Distributed it through the hub and promoted it in the **CORD (COVID-19) challenge** |
| **2. Task trainers** | **NYU researchers** | Built **Jiant**, a test bed for comparing Transformers on many semantic tasks and different pretraining approaches. Used the Transformers API as a **generic front-end** to fine-tune many models, which led to research on **BERT's structure** (Tenney et al., 2019) |
| **3. Application users** | **Plot.ly** | Wanted **automatic document summarization** that was scalable and simple to deploy, with **no training**. Found **DistilBART** (pretrained and fine-tuned for fast, accurate summarization) in the hub and deployed it directly, with **no ML research or expertise needed** |

> *Small detail:* The paper's text says SciBERT used data from **PubMed**, while the model card shown in Figure 3 says the training corpus is papers from **Semantic Scholar** (1.14M papers, 3.1B tokens, full text). Check the SciBERT paper if you need to cite it.

---

## 5. Pages 6-7: Deployment

> "Different users have different production needs, and deployment often requires solving significantly different challenges than training."

### 5.1 Framework interoperability
- Models are available in **both PyTorch and TensorFlow**, with **interoperability**: a model trained in one framework can be **saved with standard serialization and reloaded in the other** seamlessly. This makes it easy to switch frameworks during a model's lifetime (training, serving, and so on).

### 5.2 Framework-specific deployment

| Framework | Options |
|---|---|
| **PyTorch** | **TorchScript** (an intermediate representation that runs more efficiently in Python or in high-performance environments such as **C++**); run through **TorchServe** (the paper writes "TorchServing") |
| **TensorFlow** | Its own **serving options** within the TensorFlow ecosystem |

### 5.3 ONNX export (Open Neural Network Exchange)
- Transformers can **convert models to ONNX**, which allows running in a **standardized, interoperable format** and also brings **significant speedups**.
- **Figure 4**: median inference speedup **with ONNX Runtime over PyTorch**, from experiments with the ONNX team:

| Setting | BERT-base-cased | RoBERTa-base | GPT-2 |
|---|---|---|---|
| **CPU** | 1.28× | 1.19× | 1.76× |
| **GPU, FP32** | 2.16× | 2.24× | 1.94× |
| **GPU, FP16** | 3.93× | 3.94× | 3.50× |

- The text summarizes this as "nearly a **4× speedup**" (the FP16 GPU case).
- The team was also experimenting with other intermediate formats such as **JAX/XLA** and **TVM** (compare with the SciPy 1.0 notes on XLA and the PyTorch 2 notes on TVM).

### 5.3 Edge devices
- Models can use **adapters to convert to CoreML weights** for **iOS apps**, enabling on-device ML. Code is available (`swift-coreml-transformers`); **similar methods can be used for Android**.

---

## 6. Page 7: Conclusion

- As Transformers and pretraining play a larger role in NLP, models must be **accessible to researchers and end-users**.
- Transformers is an **open-source library and community** to **access large pretrained models, build and experiment on top of them, and deploy them** in downstream tasks with state-of-the-art performance.
- It "has gained significant **organic traction**" and is set up to keep providing **core infrastructure** while helping people access new models.

---

## 7. Modern Update (What Changed Since 2020)

These points are **not from the paper**. They are orientation notes from my own knowledge, so check the current docs.

| In the paper (2020) | Today |
|---|---|
| Mostly **encoder (BERT-like), decoder (GPT-like) and seq2seq** NLP models | The library now also covers **very large decoder-only language models (LLMs)**, and **vision, audio and multimodal** models |
| 2,097 hub models | The Hub is **vastly larger** and now also hosts **datasets** and **demo apps (Spaces)** |
| PyTorch and TensorFlow | **JAX/Flax** is also supported (support level varies by model); PyTorch is the main focus |
| Rust `tokenizers` as a new default | Fast tokenizers are the standard; the **`datasets`**, **`accelerate`**, **`peft`** (parameter-efficient fine-tuning, for example LoRA) and **`evaluate`** libraries now sit around it |
| Fine-tuning via example scripts | A **`Trainer`** class and many recipes; plus the high-level **`pipeline()`** API for one-line inference |
| Deployment: TorchScript, ONNX, CoreML | Still relevant, plus quantization, **`torch.compile`** (see the PyTorch 2 notes), the **Optimum** library for ONNX/hardware backends, and dedicated inference servers |
| Hub accessed with the `transformers-cli` | Use the **`huggingface_hub`** library and `huggingface-cli` |

*Why this matters:* The three-block design (tokenizer, model, head) and `from_pretrained` loading are still how the library works today. The rest grew around them.

---

## 8. Quick Revision Sheet

### 8.1 Design in one table

| Concept | Summary |
|---|---|
| **Model = tokenizer + transformer + head** | Text → IDs → contextual vectors → task output |
| **Base class** | Computation graph from embeddings through self-attention to hidden states; one file per model; close to the original code |
| **Head classes** | `XXXForSequenceClassification`, `XXXForQuestionAnswering`, `XXXForMaskedLM`, ... |
| **Auto classes** | `AutoTokenizer`, `AutoModel`, ...: pick the right class from the pretrained name/config |
| **Tokenizers** | Store vocab; encode/decode; special tokens; truncation; Rust-based fast version |
| **Model Hub** | Community pretrained models; landing page; model card; live inference widget |
| **Deployment** | PyTorch ↔ TensorFlow, TorchScript, ONNX, CoreML |

### 8.2 Key terms

| Term | Meaning |
|---|---|
| **Pretraining** | Training on generic text to learn language before the specific task |
| **Fine-tuning** | Further training a pretrained model on a task, usually with a new head |
| **Contextual embedding** | A vector for a token that depends on the surrounding words |
| **Masked LM** | Predict hidden tokens (BERT style) |
| **Autoregressive LM** | Predict next token (GPT style) |
| **Seq2seq** | Encoder-decoder model producing a new sequence (T5, BART) |
| **Token / subword** | A unit of text (word piece) in the vocabulary |
| **BPE / WordPiece / SentencePiece** | Subword tokenization methods |
| **Head** | Task-specific output layer(s) on top of the transformer |
| **Model card** | Documentation of a model's training, data, intended use and biases |
| **Model Hub** | Central place to share and download models |
| **ONNX** | A standard format for exchanging and optimizing neural nets |
| **TorchScript** | PyTorch's serializable intermediate representation |
| **CoreML** | Apple's format for on-device models |
| **DistilBERT / DistilBART** | Smaller, faster models made by distillation |

### 8.3 Key numbers

| Fact | Value |
|---|---|
| External contributors | over 400 |
| License | Apache 2.0 |
| Hub models at time of writing | 2,097 |
| Download window shown in Fig. 1 | Oct 2019 to May 2020 |
| ONNX speedups (Fig. 4) | CPU 1.19× to 1.76×; GPU FP32 1.94× to 2.24×; GPU FP16 3.50× to 3.94× |
| Heads in the table | 7 |
| Tokenizer types listed | 7 |

### 8.4 Five big ideas of the paper
1. **Unified API** across many Transformer architectures, so switching models is easy.
2. **Every model = tokenizer + transformer + head**, which separates the pretrained "knowledge" from the task-specific output.
3. **Readable, hackable code:** one file per model, close to the original implementation.
4. **A community Model Hub** (with model cards and live demos) turns pretraining into a shared resource: "a single pretraining run facilitates fine-tuning on many specific tasks."
5. **Production-ready:** PyTorch/TensorFlow interoperability, TorchScript, ONNX (up to about 4× speedup) and on-device CoreML.

---

## 9. Self-Test Questions

1. What are the two main drivers of recent NLP progress named in the abstract?
2. Why does the paper say the Transformer became the dominant NLP architecture?
3. What practical challenges arise because Transformers and pretraining are so widely used?
4. Which two earlier projects inspired the library's structure, and which project inspired its caching of pretrained models?
5. How does Transformers differ from Torch Hub and TensorFlow Hub?
6. What are the three building blocks of every model? What does each do?
7. What is the difference between masked, autoregressive and sequence-to-sequence Transformers? Give examples of each.
8. Name the specialty model groups and one model in each.
9. What is the role of the base class, and why is each model usually in a single file?
10. What are `Auto` classes and what do they let you do?
11. What can a tokenizer do beyond mapping tokens to IDs?
12. Why did the library move to a Rust tokenizer?
13. What is a head? What naming pattern do head classes follow?
14. Name the seven heads in Figure 2, with one task for each.
15. Which heads are released for a pretrained model like BERT, and why does that matter?
16. How does a user upload a model, and how do they load one?
17. What information goes into a model card?
18. What does the hub's live inference widget need to work, and why can this hub offer it while general hubs cannot?
19. Describe the three community case studies (architect, trainer, user).
20. What deployment paths does the paper mention? What speedup did ONNX give and in which setting?
21. How are models moved between PyTorch and TensorFlow?
22. How can models be run on phones?

<details>
<summary>Answers</summary>

1. Advances in model architecture (Transformers) and model pretraining.
2. It scales with training data and model size, allows efficient parallel training, and captures long-range sequence features; it beat CNNs and RNNs on understanding and generation tasks.
3. Systems are needed to train, analyze, scale and augment the models on many platforms, and to distribute, fine-tune, deploy and compress the core pretrained models.
4. tensor2tensor and the original BERT source code inspired the structure; AllenNLP inspired easy caching of pretrained models.
5. It is domain-specific (NLP Transformers), so it can offer automatic support for model analysis, usage, deployment, benchmarking and replicability; the others are framework-specific collections of parameters.
6. Tokenizer (raw text to index encodings), transformer (indices to contextual embeddings), head (embeddings to a task-specific prediction).
7. Masked: predict hidden tokens from context, such as BERT and RoBERTa. Autoregressive: predict the next token from previous ones, such as GPT/GPT-2, Transformer-XL, XLNet. Seq-to-seq: map an input sequence to an output sequence, such as BART, T5, MarianMT.
8. Multimodal (MMBT), long-distance (Reformer, Longformer), efficient (ALBERT, ELECTRA, DistilBERT), multilingual (XLM/XLM-RoBERTa).
9. It implements the computation graph from embeddings through self-attention layers to the final hidden states, closely following the original implementation so users can dissect it; one file per model makes extension easy.
10. Classes that automatically instantiate the right tokenizer/model from the configuration of a named pretrained model, enabling quick switching between models and even frameworks.
11. Add special tokens and extra mappings, resize the vocabulary, produce token type indices, and truncate to the model's maximum length accounting for special tokens.
12. Python tokenization is often too slow for very large datasets; the Rust `tokenizers` library speeds up both training and deployment.
13. An extra wrapper class on the base model that adds a task-specific output layer and optional loss; named `XXXForSequenceClassification` and similar, where `XXX` is the model name.
14. Language modeling (generation), sequence classification (sentiment), question answering (reading comprehension), token classification (NER), multiple choice (text selection), masked LM (pretraining), conditional generation (translation, summarization).
15. The heads used to pretrain the model (for BERT: language modeling and next-sentence prediction), so users can adapt it with the original pretraining objectives; the same core parameters can also be paired with other heads.
16. Create an account and use a command-line interface to upload an archive of tokenizer, transformer and head (trained with the library or converted from another checkpoint); load with `from_pretrained` using the model's canonical name in about two lines of code.
17. Training properties, a citation, datasets used for pretraining, and caveats about known biases.
18. Metadata about the model's structure, which allows the page to deploy the model on the fly; the hub is specific to Transformer models, so it knows how to run them, unlike general framework-agnostic hubs.
19. Architects: AllenAI built and shared SciBERT (and used the hub in the CORD COVID-19 challenge). Trainers: NYU built Jiant and used the API as a front-end to fine-tune many models, leading to research on BERT's structure. Users: Plot.ly deployed DistilBART for summarization directly from the hub with no ML expertise.
20. PyTorch/TensorFlow interoperability, TorchScript/TorchServe, TensorFlow serving, ONNX, and CoreML for iOS (similar for Android). ONNX gave nearly 4× (up to about 3.9×) in the GPU FP16 setting for BERT, RoBERTa and GPT-2.
21. Save the model with standard serialization in one framework and reload from the saved files in the other.
22. Convert them with adapters to CoreML weights for iOS apps; similar methods work for Android.

</details>

---

## 10. Try It Yourself (Modern `transformers`)

> The APIs below are from recent versions. The `pipeline` function and Trainer exist in modern releases but are **not described in the paper**. Model downloads need internet access and some disk space. If an argument name differs in your version, check the docs.

```bash
pip install transformers torch datasets
```

### 10.1 One-line inference with `pipeline` (not in the paper)
```python
from transformers import pipeline

clf = pipeline("sentiment-analysis")                    # downloads a default model
print(clf("Transformers makes NLP easy!"))

fill = pipeline("fill-mask", model="bert-base-uncased")  # Masked LM head
print(fill("Paris is the [MASK] of France.")[0])

gen = pipeline("text-generation", model="gpt2")          # Language modeling head
print(gen("The Transformer architecture", max_new_tokens=20)[0]["generated_text"])

summ = pipeline("summarization", model="sshleifer/distilbart-cnn-12-6")   # DistilBART from Case 3
text = ("The tower is 324 metres tall, about the same height as an 81-storey building. "
        "Its base is square, measuring 125 metres on each side. During its construction, "
        "the Eiffel Tower surpassed the Washington Monument to become the tallest man-made "
        "structure in the world.")
print(summ(text, max_length=40, min_length=10)[0]["summary_text"])
```

### 10.2 The three blocks, one at a time
```python
import torch
from transformers import AutoTokenizer, AutoModel, AutoModelForSequenceClassification

name = "distilbert-base-uncased"

# (a) Tokenizer: text -> index encodings
tok = AutoTokenizer.from_pretrained(name)
enc = tok("Transformers are great!", return_tensors="pt")
print(enc["input_ids"])
print(tok.convert_ids_to_tokens(enc["input_ids"][0]))     # includes special tokens [CLS], [SEP]

# (b) Transformer: indices -> contextual embeddings
model = AutoModel.from_pretrained(name)                   # the base model (the paper's two-line example)
with torch.no_grad():
    out = model(**enc)
print(out.last_hidden_state.shape)                        # (1, seq_len, 768): one vector per token

# (c) Head: embeddings -> task prediction
clf = AutoModelForSequenceClassification.from_pretrained(name, num_labels=2)
# You will see a warning: the classification head's weights are newly initialized.
# That is the paper's idea in action: same pretrained transformer, new head to fine-tune.
logits = clf(**enc).logits
print(logits.shape)                                       # (1, 2)
```

### 10.3 Different heads on the same checkpoint
```python
from transformers import (AutoModelForTokenClassification, AutoModelForQuestionAnswering,
                          AutoModelForMaskedLM)

name = "bert-base-uncased"
for cls in [AutoModelForSequenceClassification, AutoModelForTokenClassification,
            AutoModelForQuestionAnswering, AutoModelForMaskedLM]:
    m = cls.from_pretrained(name)
    print(cls.__name__, "->", type(m).__name__)
# The same transformer body, a different head each time (see the heads table in Section 3.6).
```

### 10.4 Switching models = changing one string
```python
for name in ["distilbert-base-uncased", "bert-base-uncased", "roberta-base"]:
    tok = AutoTokenizer.from_pretrained(name)
    print(name, tok("Hello world")["input_ids"])    # each model has its own tokenizer and vocabulary
```

### 10.5 A small fine-tuning run (not in the paper)
```python
from datasets import load_dataset
from transformers import (AutoTokenizer, AutoModelForSequenceClassification,
                          DataCollatorWithPadding, Trainer, TrainingArguments)
import numpy as np

name = "distilbert-base-uncased"
tok = AutoTokenizer.from_pretrained(name)

ds = load_dataset("imdb")
ds = ds.map(lambda b: tok(b["text"], truncation=True, max_length=256), batched=True)
train = ds["train"].shuffle(seed=0).select(range(2000))       # small subsets for a quick demo
test  = ds["test"].shuffle(seed=0).select(range(500))

model = AutoModelForSequenceClassification.from_pretrained(name, num_labels=2)

def accuracy(eval_pred):
    logits, labels = eval_pred
    return {"accuracy": float((np.argmax(logits, axis=-1) == labels).mean())}

args = TrainingArguments(output_dir="imdb-demo", num_train_epochs=1,
                         per_device_train_batch_size=16, report_to="none")
trainer = Trainer(model=model, args=args, train_dataset=train, eval_dataset=test,
                  data_collator=DataCollatorWithPadding(tok), compute_metrics=accuracy)
trainer.train()
print(trainer.evaluate())
# Note: some argument names changed across versions (for example evaluation_strategy -> eval_strategy);
# this sketch avoids them. Training on CPU is slow; use a GPU if you can.
```

### 10.6 Share a model (concept from Section 4)
```python
# After logging in (huggingface-cli login), you can publish your fine-tuned model and tokenizer:
# model.push_to_hub("my-imdb-distilbert")
# tok.push_to_hub("my-imdb-distilbert")
# Anyone can then load it with AutoModel*.from_pretrained("your-username/my-imdb-distilbert")
```

**Suggested exercises:**
1. Run the three `pipeline` examples and then re-run them with different model names from the Hub. Notice nothing else changes.
2. Print the tokens for a long or rare word with BERT's tokenizer and GPT-2's tokenizer. Compare WordPiece and byte-level BPE.
3. Load `AutoModelForSequenceClassification` twice with different `num_labels` and inspect the classifier layer shape.
4. Count the parameters of `AutoModel` vs `AutoModelForSequenceClassification` (the head is tiny compared with the body).
5. After finishing the PyTorch 2 notes, try `model = torch.compile(model)` on a Transformers model and time inference before and after.

---

## 11. Reading Order for Your Papers

| Order | Paper | You learn |
|---|---|---|
| 1 | NumPy array (2011) | How arrays work in memory |
| 2 | Cython (2011) | Making loops fast, calling C/Fortran |
| 3 | Array programming with NumPy (2020) | NumPy's role and ecosystem |
| 4 | SciPy 1.0 (2020) | The algorithm layer |
| 5 | pandas (2010) | Labelled tables and time series |
| 6 | scikit-learn (2011) | Classical machine learning with a consistent API |
| 7 | Jupyter (2016) | Interactive, reproducible notebooks |
| 8 | Attention Is All You Need (2017) | The Transformer architecture |
| 9 | PyTorch 2 (2024) | Compiling models for speed |
| 10 | **Hugging Face Transformers (2020)** | **Using and sharing pretrained Transformers** |

*A natural study flow for AI:* NumPy → scikit-learn (classical ML) → **Attention Is All You Need** (the architecture) → **Hugging Face Transformers** (use pretrained models) → PyTorch 2 (make them fast).

---

*Notes prepared from "Transformers: State-of-the-Art Natural Language Processing" (Wolf et al., EMNLP 2020 System Demonstrations, pp. 38-45). Section 7 (modern update) and Section 10 (practice code) are my own additions for orientation and are not claims from the paper. I haven't run the code here, so treat it as a starting point.*
