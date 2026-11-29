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

## Interview-ready explanation

> “I built a local Transformer attention visualizer with FastAPI and a small
> browser UI. For each token, I combine a deterministic toy feature vector
> with sinusoidal positional encoding, calculate Q, K, and V, apply scaled
> dot-product attention and row-wise softmax, and visualize the resulting
> weights for two heads. The project is deliberately not a trained language
> model: its fixed features and projections demonstrate the mechanics, not
> semantic understanding. I tested both the attention math and the API,
> including validation and the row-sum invariant.”

Be explicit in interviews that this is a **learning visualization**, not
production inference. A sensible next step is to compare it with attention
from an openly licensed pretrained model, after learning model loading and
licensing in Week 3.

## Important concepts to explain

- **RNN family:** RNNs carry a hidden state through a sequence. LSTMs and GRUs
  use gates to help retain useful information over longer sequences.
- **Seq2Seq:** an encoder turns an input sequence into representations; a
  decoder produces an output sequence. Older designs often relied on one
  context vector; attention lets a decoder consult encoder positions.
- **Transformer:** self-attention relates positions without processing them
  one at a time like a recurrent layer. Position information is needed
  because attention alone does not encode token order.
- **Multi-head attention:** separate learned projections let heads form
  different relationships. This project's fixed rotations and scales are
  only a visualization aid.
- **Autoencoder and latent space:** an encoder compresses input into a latent
  representation and a decoder reconstructs it. This is a separate
  encoder-decoder use of those terms, not the same thing as Transformer
  encoder-decoder attention.
- **Responsible AI and deepfakes:** generated media can mislead or violate
  consent. Consider bias, disclosure, provenance, privacy, and human review;
  don't treat model output as verified evidence.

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
