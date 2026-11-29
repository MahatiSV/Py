# Week 2: Transformer Attention Visualizer

A small, interactive teaching project for **Week 2: Foundations of Generative
AI (Days 8–14)**. Paste a short sentence and inspect how token positions,
queries, keys, values, scaled dot-product attention, and two attention heads fit together.

## Get started

You need Python 3.10+ and [uv](https://docs.astral.sh/uv/). From this folder,
run:

```powershell
uv sync
uv run uvicorn main:app --reload
```

Open `http://127.0.0.1:8000` in your browser. To run the tests:

```powershell
uv run pytest
```

The app and its calculations run on this computer. It calls no external
service and uses no API key, paid model, Hugging Face download, or GPU. The
first `uv sync` needs an internet connection to download the free Python
dependencies; using the app after that does not.

## What to try

1. Start with **“The model reads each word in context”**.
2. Compare the two attention heatmaps. Each row is the token asking a
question; each column is a token it can attend to. Brighter cells have larger attention weights. Every row sums to 1.
3. Expand **Position encodings** and **Q, K, V and context vectors** to inspect the numbers behind the visual.
4. Try repeated words, a different word order, punctuation, and your own
   short sentence. The demo accepts at most 16 tokens.

## What the project actually calculates

For each token, the demo makes a deterministic four-number **toy feature
vector** from its spelling and adds a four-number sinusoidal positional
encoding. It applies fixed rotations and scales to create Q, K, and V for
two distinct heads, then calculates:

```text
scores = Q × Kᵀ / √4
weights = softmax(scores, row-wise)
context = weights × V
```

This makes the attention data flow and row-wise softmax inspectable. The
feature vectors and projections are **not learned**; this is not a pretrained
Transformer and the weights do not measure real meaning, relevance, or
resume/JD fit. Real models learn embeddings and projection matrices from data.
The demo shows each head separately; a full Transformer also concatenates
head outputs, applies an output projection, residual connections,
normalization, and feed-forward layers.

## Week 2 learning map

| Syllabus topic | Where it appears |
| --- | --- |
| RNNs, LSTMs, and GRUs | README comparison: sequential processing vs. attention. No recurrent model is trained here. |
| Seq2Seq and encoder-decoder | README explains how encoder and decoder attention fit translation/generation. |
| Autoencoders and latent space | README explains the encoder's compressed representation; not implemented in this attention demo. |
| Transformer architecture | UI flow and this README explain token, position, attention, and later Transformer blocks. |
| Self-attention and multi-head attention | Two interactive attention heatmaps and their Q/K/V/context vectors. |
| Positional encoding | Sinusoidal position values are added to each toy token feature vector and displayed. |
| Deepfakes and responsible AI | README discussion: synthetic media, consent, provenance, bias, and human review. No media is generated. |

## Technical Background

**RNNs and sequence processing:** RNNs carry hidden state through sequences but process one step at a time, which can lose long-term dependencies. LSTMs and GRUs use gates to mitigate this. Transformers replace recurrence with parallelizable attention.

**Seq2Seq and encoder-decoder:** Sequence-to-sequence models separate encoding and decoding. Early designs used a single context vector; attention lets decoders access all encoder positions.

**Self-attention in Transformers:** Attention relates all positions simultaneously without recurrence. Position information is added separately via positional encoding because attention alone does not encode sequence order.

**Multi-head attention:** Separate projections (learned in real models, fixed here for visualization) let each head attend to different relationships. Outputs are concatenated before the next layer.

## Project files

```text
main.py                  # FastAPI app and local routes
schemas.py               # Validated request and response models
attention.py             # Toy features, positional encoding, and attention math
static/index.html        # Browser interface
static/styles.css        # Local styling
static/app.js            # Heatmaps and interactive requests
tests/test_attention.py  # Math and input-limit tests
tests/test_api.py        # API and static-page tests
pyproject.toml           # Runtime and test dependencies
```
