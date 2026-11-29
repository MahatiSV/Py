# Week 2: Transformer Attention Visualizer

An interactive learning project for **Week 2: Foundations of Generative AI (Days 8–14)**. 
Paste a sentence and inspect how DistilBERT tokenizes, embeds, and applies multi-head attention
across its six Transformer layers.

## Get started

You need Python 3.10+ and [uv](https://docs.astral.sh/uv/). From this folder, run:

```powershell
uv sync
uv run uvicorn main:app --reload
```

Open `http://127.0.0.1:8000` in your browser. To run the tests:

```powershell
uv run pytest
```

The app runs locally—no external API calls, keys, or GPU required. The first `uv sync` 
downloads free dependencies; afterwards, no internet needed. DistilBERT weights (91M) are 
cached after the first embedding or attention request.

## Endpoints and modes

### `/api/attention` — Toy demonstration

A fixed, non-learned attention implementation using synthetic features and sinusoidal 
positional encoding. Shows the mechanics of scaled dot-product attention with two distinct 
heads. Useful for understanding the math before looking at real weights.

### `/api/embeddings` — Token embedding pipeline

Takes your input text and routes it through DistilBERT's actual embedding layers:

1. **Tokenization**: Text → token IDs (using the DistilBERT tokenizer).
2. **Token embeddings**: Each token ID → 768-dimensional learned embedding.
3. **Position embeddings**: Each position (0, 1, 2, ...) → 768-dimensional embedding.
4. **Combined**: Token + position embeddings added together.
5. **Normalized**: Layer normalization applied before the first Transformer layer.

Each stage is inspectable: view the L2 norm and first 8 dimensions of each vector.

### `/api/real-attention` — Actual DistilBERT attention

Extracts and calculates attention from one selected layer and head:

- **Layer index**: 0 to 5 (DistilBERT has 6 Transformer layers).
- **Head index**: 0 to 11 (each layer has 12 attention heads).

For the selected head:

1. **Query, Key, Value extraction**: Takes layer's learned linear projections of hidden states.
2. **Scaled dot-product attention**:
   - Raw scores: Q × K<sup>T</sup>
   - Scaled scores: scores / √(head_dim)
   - Attention weights: softmax(scaled scores)
3. **Context vectors**: weights × V for each query position.
4. **Multi-head output**: Concatenates all 12 heads' outputs and applies the learned output projection.
5. **Verification**: Compares manual calculation against the model's reference output (should match exactly).

## What to try

1. **Embeddings**: Enter a short sentence and inspect how real token embeddings differ from random vectors. Notice L2 norms and position encoding patterns.
2. **Real attention, layer 0, head 0**: Compare raw scores vs. scaled scores vs. attention weights. Notice which token pairs get high attention.
3. **Switch heads**: Try layer 0, heads 1–11 to see how different heads specialize (some attend to punctuation, others to syntax, etc.).
4. **Longer text**: Input a sentence with 20+ tokens. Observe how attention compresses information across positions.
5. **Compare modes**: Use the toy attention first to verify you understand softmax and row-wise normalization; then inspect real attention to see learned behavior.

## Limitations

- **Tokenization**: DistilBERT's WordPiece tokenizer may split words into subword pieces. Single-word tokens will show real embedding behavior; multi-token words will show how the model represents fragmented input.
- **Sequence length**: Maximum 64 tokens. DistilBERT in production handles 512 tokens, but 64 is enough to see attention patterns.
- **Static visualization**: Each head's weights are shown as a 2D heatmap. In full inference, all 12 heads' outputs are concatenated and projected; this visualizer shows them independently.
- **Device**: The model runs on CPU by default or GPU if available (`torch.cuda.is_available()`).

## Week 2 learning coverage

| Topic | Implementation |
| --- | --- |
| **RNNs, LSTMs, GRUs** | Toy attention endpoint demonstrates why Transformers replaced recurrence: parallelizable, no hidden state decay. |
| **Seq2Seq, encoder-decoder** | Real attention endpoint shows the encoder-side attention. Decoder would apply causal masking (future tokens masked). |
| **Autoencoders, latent space** | Embedding endpoint shows how token embeddings (768-dim vectors) form a compressed representation for the Transformer. |
| **Transformer architecture** | Six layers, twelve heads per layer, full encoder attention. No cross-attention (this is encoder-only). |
| **Self-attention, multi-head** | Real attention endpoint lets you inspect individual heads across all six layers. |
| **Positional encoding** | Embedding endpoint shows real DistilBERT position embeddings (not sinusoidal, but learned). |

## How it works

**Tokenization and embedding pipeline** (`embeddings.py`):
1. Tokenize input using DistilBERT's WordPiece tokenizer (adds [CLS] at start, [SEP] at end).
2. Look up token embeddings (learned, 768-dim).
3. Add position embeddings (also learned, one per position).
4. Apply layer normalization.
5. Output becomes input to the first Transformer layer.

**Real multi-head attention** (`real_attention.py`):
1. Take hidden states from a specified layer's input.
2. Apply three learned linear projections (Q, K, V) to split into 12 heads.
3. For one selected head:
   - Compute raw scores (Q × K<sup>T</sup>)
   - Scale by √(head_dim)
   - Mask padding tokens
   - Apply softmax to get attention weights
   - Multiply weights by value vectors
4. Concatenate outputs from all 12 heads and apply output projection.
5. Compare against the model's reference output for verification.

**Toy attention** (`attention.py`):
1. Create a fixed 4-dimensional feature vector from each token's spelling.
2. Add sinusoidal position encoding.
3. Apply fixed (non-learned) linear projections for two distinct heads.
4. Calculate scaled dot-product attention and softmax.
5. No actual learned behavior, but shows the math clearly.

## Project files

```text
main.py                  # FastAPI routes for three endpoints
schemas.py               # Pydantic models for requests and responses
attention.py             # Toy attention math (deterministic, non-learned)
embeddings.py            # Token and position embedding extraction
real_attention.py        # DistilBERT attention inspection (layer/head selection)
model_loader.py          # Load and cache pretrained DistilBERT
static/index.html        # Three-panel UI (toy, embeddings, real attention)
static/styles.css        # Layout and heatmap styling
static/app.js            # API calls and interactive heatmap rendering
tests/test_attention.py  # Toy attention math and softmax invariants
tests/test_api.py        # Endpoint validation and model loading
pyproject.toml           # Dependencies (fastapi, transformers, torch, pytest)
```

## Implementation notes

- **Model caching**: `model_loader.py` uses `@lru_cache` to load DistilBERT only once; subsequent requests reuse the same weights.
- **Device selection**: Automatically uses GPU if available, falls back to CPU.
- **Eager attention**: DistilBERT is loaded with `attn_implementation="eager"` to use standard PyTorch attention (not Flash Attention), making the computation transparent.
- **Verification step**: `real_attention.py` calls the model with `output_attentions=True` and compares manually calculated weights to the reference—catches implementation errors.
- **Heatmap rendering**: `app.js` renders attention weights as color-mapped matrices in the browser, with row labels (query tokens) and column labels (key tokens).

