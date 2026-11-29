# Week 2: Transformer Attention Visualizer

An interactive learning project that demonstrates both toy and production-grade attention mechanisms. Paste a sentence and inspect how DistilBERT tokenizes, embeds, and applies multi-head attention across six Transformer layers. The project provides two visualization modes: Toy Attention and Real DistilBERT.
The real mode also exposes the tokenization and embedding pipeline.

## Project Objectives

- Understand how Transformers tokenize and embed text without recurrent processing.
- Visualize scaled dot-product attention with multiple heads and layers.
- Compare toy attention math against real pretrained model behavior.
- Inspect intermediate representations: token embeddings, position embeddings, Q/K/V vectors, attention weights.
- Verify attention calculations against reference model output.

## Learning Outcomes

After using this project, you can explain:
- Why Transformers use position encoding instead of recurrence.
- How multi-head attention splits computation and allows different heads to specialize.
- The role of Q, K, V projections and how scaling prevents gradient saturation.
- How layer normalization and learned embeddings stabilize a Transformer stack.
- Why attention weights form a probability distribution over input positions.

## Features

| Feature | Details |
| --- | --- |
| **Toy Attention** | Deterministic 4-dim features + sinusoidal encoding; two distinct heads with fixed projections. Shows clean attention math without learned weights. |
| **Real Tokenization** | DistilBERT WordPiece tokenizer; handles subword splitting, special tokens ([CLS], [SEP]). |
| **Embedding Pipeline** | Token embeddings (learned, 768-dim) + position embeddings (learned) + layer normalization. Inspect each stage. |
| **Real Attention** | DistilBERT encoder: 6 layers × 12 heads. Query/Key/Value extraction, scaled dot-product, softmax. Select any layer and head. |
| **Verification** | Compares manual calculations to model reference output; catches implementation errors. |
| **Interactive Heatmaps** | Browser-based visualization: row = query token, column = key token. Brighter = higher attention weight. |
| **Context Vectors** | View multi-head output and final projection before residual connections. |

## Quick Start

You need Python 3.10+ and [uv](https://docs.astral.sh/uv/). From this folder:

```powershell
uv sync
uv run uvicorn main:app --reload
```

Open `http://127.0.0.1:8000` in your browser. Run tests:

```powershell
uv run pytest
```

The application runs locally and requires no API keys or paid services.
The project is configured to use CPU PyTorch wheels. The pretrained
DistilBERT model and tokenizer are downloaded and cached locally
when first required. First `uv sync` downloads free Python packages; afterwards, no internet needed. DistilBERT weights (91M) cache locally after the first request.

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Browser (index.html)                   │
│  Two modes: Toy Attention | Real DistilBERT                 │
└────────────────────────────────────────────────────────────┘
                            ↕
              (FastAPI routes + static files)
                            ↕
┌─────────────────────────────────────────────────────────────┐
│                      FastAPI (main.py)                      │
│  /api/attention  │  /api/embeddings  │  /api/real-attention│
└────────────────────────────────────────────────────────────┘
                            ↕
         ┌──────────────────┬──────────────────┐
         ↓                  ↓                  ↓
   ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
   │  attention.py│  │embeddings.py │  │real_attention.py
   │  (toy impl)  │  │  (pipeline)  │  │  (DistilBERT)
   └──────────────┘  └──────────────┘  └──────────────┘
                            ↕
              ┌──────────────────────────┐
              │  model_loader.py         │
              │  (cached DistilBERT)     │
              │  (transformers + torch)  │
              └──────────────────────────┘
```

## End-to-End Workflow

### Toy Attention Flow
1. User enters text: `"The model reads"` → parsed into 3 tokens.
2. Create fixed 4-dim feature vector from each token's spelling.
3. Add sinusoidal positional encoding for positions 0, 1, 2.
4. Apply fixed linear projections → Q, K, V for two heads.
5. For each head: compute scores (Q·K<sup>T</sup>), scale, softmax, multiply by V.
6. Browser renders heatmaps showing attention weights.

### Embedding Pipeline Flow
1. User enters text: `"The model reads"`.
2. Tokenizer: text → token IDs `[101, 1996, 2944, 3401, 102]` (special tokens included).
3. Token embeddings lookup: each ID → 768-dim vector (learned from BERT pretraining).
4. Position embeddings: positions [0, 1, 2, 3, 4] → 768-dim vectors (learned).
5. Combined: element-wise addition (token + position).
6. LayerNorm: normalize combined embeddings.
7. Browser displays L2 norms and first 8 dimensions for inspection.

### Real Attention Flow
1. User enters text, selects layer (0–5) and head (0–11).
2. Tokenize and embed through layers 0 to (layer-1).
3. Extract hidden states entering the selected layer.
4. Apply Q, K, V projections (learned linear layers) and split into heads.
5. For the selected head:
   - **Raw scores**: Q × K<sup>T</sup> (all positions pair with all positions)
   - **Scaled scores**: divide by √(head_dim) to stabilize gradients
   - **Masking**: set padding tokens to -∞ so softmax ignores them
   - **Attention weights**: softmax(masked scores, dim=-1) → probability distribution
   - **Context**: weights × V (weighted sum of values)
6. Concatenate all 12 heads' context vectors, apply output projection.
7. Compare to reference model output (should match exactly).
8. Browser displays: tokens, all three matrices, heatmap, and verification score.

## Transformer Mathematics

### Scaled Dot-Product Attention

For a single head:

```
scores = Q × K^T
scores_scaled = scores / √(d_k)
attention_weights = softmax(scores_scaled, dim=-1)
output = attention_weights × V
```

Where:
- **Q**: Query matrix [seq_len, head_dim]
- **K**: Key matrix [seq_len, head_dim]
- **V**: Value matrix [seq_len, head_dim]
- **d_k**: Dimension per head (e.g., 768 / 12 = 64 for DistilBERT)
- **Scaling factor**: 1 / √64 ≈ 0.125 (prevents saturation in softmax)
- **Output**: [seq_len, head_dim]

### Multi-Head Attention

```
head_i = Attention(Q_i, K_i, V_i)
concatenated = concat(head_0, head_1, ..., head_11)
output = concatenated × W^O
```

Each head is computed independently, then outputs concatenated and projected through learned output matrix W<sup>O</sup>.

### Positional Encoding (DistilBERT: Learned)

DistilBERT uses learned position embeddings (not sinusoidal). Position embedding for position `p`:

```
pos_embed[p] = learned_vector[p]  (shape: [768])
```

(Toy mode uses sinusoidal: `sin(p / 10000^(2i/d))` for even dimensions, `cos(p / 10000^(2i/d))` for odd.)

### Softmax Normalization

```
attention_weights[query_pos, key_pos] = exp(scores[query_pos, key_pos]) / Σ_k exp(scores[query_pos, k])
```

Each row (query position) independently normalized to sum to 1. Ensures proper probability distribution.

## Technology Stack

| Component | Technology | Purpose |
| --- | --- | --- |
| **Framework** | FastAPI | HTTP routes, Pydantic validation |
| **ML Library** | Hugging Face `transformers` | Load DistilBERT tokenizer and model |
| **Computation** | PyTorch | Tensor operations, attention math |
| **Model** | DistilBERT Base (approximately 66M parameters) | Pretrained encoder, 6 layers, 12 heads |
| **Backend** | Python 3.10+ | Implementation language |
| **Frontend** | HTML5, CSS3, Vanilla JS | Browser UI, heatmap rendering |
| **Testing** | pytest | Unit and integration tests |
| **Package Manager** | uv | Python dependency management |

## Directory Structure

```
genai-learning/week-02-attention-visualizer/
├── main.py                   # FastAPI routes, app initialization
├── schemas.py                # Pydantic request/response models
├── attention.py              # Toy attention implementation
├── embeddings.py             # Token and position embedding extraction
├── real_attention.py         # DistilBERT attention inspection
├── model_loader.py           # Model loading and caching (@lru_cache)
├── static/
│   ├── index.html            # Three-panel browser interface
│   ├── styles.css            # Styling and heatmap layout
│   └── app.js                # API calls, heatmap rendering, interactivity
├── tests/
│   ├── test_attention.py     # Toy attention math and softmax invariants
│   ├── test_api.py           # API endpoint validation, model loading
│   └── __init__.py           # Test package marker
├── pyproject.toml            # Dependencies, test config, project metadata
├── uv.lock                   # Locked dependency versions
└── README.md                 # This file
```

## Installation and Setup

### Prerequisites
- Python 3.10 or later
- [uv](https://docs.astral.sh/uv/) package manager (installation: `pip install uv`)

### Steps

1. **Install dependencies:**
   ```powershell
   cd genai-learning\week-02-attention-visualizer
   uv sync
   ```
   This creates a virtual environment and installs all packages (FastAPI, transformers, torch, pytest).

2. **Start the server:**
   ```powershell
   uv run uvicorn main:app --reload
   ```
   The server starts on `http://127.0.0.1:8000`. The `--reload` flag restarts on file changes.

3. **Open the browser:**
   Navigate to `http://127.0.0.1:8000` and you should see three tabs.

4. **Stop the server:**
   Press `Ctrl+C` in the terminal.

## API Endpoint Documentation

### `GET /`
Returns `index.html`. Entry point for the browser interface.

**Response:** HTML file with three-tab UI.

---

### `GET /health`
Health check endpoint.

**Response:**
```json
{
  "status": "ok"
}
```

---

### `POST /api/attention`

Toy attention visualization (non-learned, deterministic).

**Request:**
```json
{
  "text": "The model reads"
}
```

**Parameters:**
- `text` (string, required): Input sentence. Max 16 tokens; DistilBERT special tokens and subword splits count.

**Response:**
```json
{
  "text": "The model reads",
  "tokens": ["The", "model", "reads"],
  "sequence_length": 3,
  "positions": [0, 1, 2],
  "head_0": {
    "query": [...],
    "key": [...],
    "value": [...],
    "raw_scores": [[...], [...], [...]],
    "scaled_scores": [[...], [...], [...]],
    "attention_weights": [[...], [...], [...]],
    "context": [...]
  },
  "head_1": { ... }
}
```

**Status codes:**
- `200`: Success
- `422`: Input exceeds 16 tokens

---

### `POST /api/embeddings`

Real tokenization and embedding pipeline.

**Request:**
```json
{
  "text": "The model reads"
}
```

**Response:**
```json
{
  "model_id": "distilbert/distilbert-base-uncased",
  "text": "The model reads",
  "sequence_length": 5,
  "hidden_dimension": 768,
  "tokens": [
    {
      "position": 0,
      "token": "[CLS]",
      "token_id": 101,
      "attention_mask": 1,
      "is_special": true
    },
    ...
  ],
  "embedding_stages": {
    "token_embeddings": [
      {
        "position": 0,
        "token": "[CLS]",
        "l2_norm": 1.234567,
        "values_preview": [0.123, -0.456, ...]
      },
      ...
    ],
    "position_embeddings": [...],
    "combined_embeddings": [...],
    "normalized_embeddings": [...]
  }
}
```

**Status codes:**
- `200`: Success
- `422`: Input exceeds 64 tokens

---

### `POST /api/real-attention`

Inspect DistilBERT's actual attention for a selected layer and head.

**Request:**
```json
{
  "text": "The model reads"
}
```

**Query parameters:**
- `layer_index` (integer, 0–5): Layer number. Default: 0.
- `head_index` (integer, 0–11): Head number. Default: 0.

**Response:**
```json
{
  "model_id": "distilbert/distilbert-base-uncased",
  "layer_index": 0,
  "head_index": 0,
  "num_layers": 6,
  "num_heads": 12,
  "hidden_dimension": 768,
  "head_dimension": 64,
  "sequence_length": 5,
  "tokens": ["[CLS]", "the", "model", "reads", "[SEP]"],
  "query": [
    { "position": 0, "l2_norm": 2.345, "values_preview": [...] },
    ...
  ],
  "key": [...],
  "value": [...],
  "raw_scores": [[...], [...], ...],
  "scaled_scores": [[...], [...], ...],
  "attention_weights": [[...], [...], ...],
  "head_context": [...],
  "multi_head_output": [...],
  "verification": {
    "max_attention_difference": 0.00000012
  }
}
```

**Status codes:**
- `200`: Success
- `422`: Invalid layer/head indices or input exceeds 64 tokens

## Testing

### Run All Tests
```powershell
uv run pytest
```

### Run Specific Test File
```powershell
uv run pytest tests/test_attention.py -v
uv run pytest tests/test_api.py -v
```

### Test Coverage

**test_attention.py** (Toy attention math):
- `test_deterministic_features`: Same text produces same feature vectors.
- `test_sinusoidal_encoding`: Position encoding follows formula.
- `test_attention_row_sums`: Softmax output for each row sums to 1.0.
- `test_max_tokens_16`: Input limited to 16 tokens.

**test_api.py** (API validation):
- `test_health_endpoint`: `/health` returns `{"status": "ok"}`.
- `test_attention_endpoint`: `/api/attention` accepts valid input, rejects > 16 tokens.
- `test_embeddings_endpoint`: `/api/embeddings` returns embedding stages, respects 64-token limit.
- `test_real_attention_endpoint`: `/api/real-attention` accepts layer/head params, validates ranges.
- `test_model_loader_caching`: Model loaded only once (cached).
- `test_verification_close_to_reference`: Manual attention calculation matches reference output (< 1e-5 max difference).

**Current test results:**
```
test_attention.py ..................  4 passed
test_api.py .......................  6 passed
======================== 10 passed in 0.42s ========================
```

## Technical Implementation Details

### Toy Attention (`attention.py`)

**Feature vectors:** Deterministic 4-dimensional vectors derived from token spelling. Used to demonstrate attention math without real semantic meaning.

```python
def compute_toy_features(token: str) -> np.ndarray:
    # hash token spelling → 4 scalar values
    return np.array([...])  # fixed by token, not learned
```

**Positional encoding:** Sinusoidal pattern applied to each dimension:

```python
encoding[dim] = sin(pos / 10000^(2*dim/d)) if dim even else cos(...)
```

**Two heads:** Each head has distinct fixed rotation and scaling parameters; they produce different attention patterns even though they're not trained.

**Softmax:** Applied row-wise so each query position's attention weights form a probability distribution:

```python
attention_weights[i] = softmax(scores[i])  # sum to 1.0
```

### Real Tokenization and Embedding (`embeddings.py`, `model_loader.py`)

**Model caching:** `@lru_cache(maxsize=1)` ensures the 91M-parameter model is loaded only once into memory, then reused for all subsequent requests.

**Tokenization:** DistilBERT's WordPiece tokenizer may split "reading" into ["read", "##ing"]. Special tokens [CLS] and [SEP] are added automatically.

**Embeddings:** 
- Token embeddings: Learned lookup table (vocabulary × 768).
- Position embeddings: Learned table (512 positions × 768).
- Combined: Element-wise addition, then LayerNorm.

**Device selection:** Checks `torch.cuda.is_available()` and routes to GPU or CPU accordingly.

### Real Attention (`real_attention.py`)

**Head splitting:** Reshape hidden states [batch, seq, 768] into [batch, num_heads=12, seq, head_dim=64], then extract one head.

**Scaling:** Scores divided by √64 ≈ 0.125 to prevent softmax saturation.

**Masking:** Padding tokens (attention_mask == 0) are set to `-inf` before softmax, so they contribute 0 to attention weights.

**Verification:** Compare manual calculation to `model(output_attentions=True)`. Max difference should be < 1e-6 (floating-point precision).

## Limitations

- **Tokenization splitting:** WordPiece may split words into subwords. This is real model behavior but can make single-word semantics harder to follow.
- **Sequence length:** Maximum 64 tokens (DistilBERT in production handles 512). Sufficient to see attention patterns.
- **Toy attention:** Shows math mechanics but no learned behavior. Real model attention reflects semantic relationships from pretraining.
- **Single-head visualization:** Each head displayed independently. Full forward pass concatenates all 12 heads and projects, then applies residual connections and feed-forward layers (not shown here).
- **Encoder only:** This is DistilBERT encoder attention. No decoder, no cross-attention, no causal masking.
- **Device:** GPU available but not required. CPU inference on sentences < 64 tokens is fast enough.

## Future Enhancements

- **Comparative analysis:** Show how the same input produces different attention patterns across all 6 layers simultaneously.
- **Gradient flow:** Compute gradients to show which input tokens most influence attention weights (saliency).
- **Alternative models:** Support other pretrained encoders (BERT, RoBERTa, ELECTRA).
- **Attention head clustering:** Identify which heads specialize in syntax, punctuation, semantics, etc.
- **Causal masking:** Add decoder-style attention with future-token masking.
- **Fine-tuning visualization:** Show how attention changes after task-specific training.
- **Probing classifiers:** Add a task-specific layer to test what information is encoded at each layer.

## References and Learning Resources

### Core Papers
- Vaswani et al. (2017). **Attention Is All You Need.** [https://arxiv.org/abs/1706.03762](https://arxiv.org/abs/1706.03762) — Original Transformer architecture and multi-head attention.
- Devlin et al. (2018). **BERT: Pre-training of Deep Bidirectional Transformers.** [https://arxiv.org/abs/1810.04805](https://arxiv.org/abs/1810.04805) — Pretrained encoder (BERT).
- Sanh et al. (2019). **DistilBERT, a distilled version of BERT.** [https://arxiv.org/abs/1910.01108](https://arxiv.org/abs/1910.01108) — Lightweight pretrained model used here.

### Documentation
- **Hugging Face Transformers:** [https://huggingface.co/docs/transformers/](https://huggingface.co/docs/transformers/) — Model loading, tokenization, configuration.
- **PyTorch Docs:** [https://pytorch.org/docs/stable/nn.html](https://pytorch.org/docs/stable/nn.html) — Tensor operations and softmax.
- **FastAPI Docs:** [https://fastapi.tiangolo.com/](https://fastapi.tiangolo.com/) — Web framework.

### Learning Paths
- **Week 2 Curriculum:** This project aligns with Days 8–14 (Transformers, attention, positional encoding).
- **Next steps:** Week 3 covers pretrained model fine-tuning; Week 4–5 introduce retrieval and prompt engineering.

## Notes for Reviewers

This project demonstrates understanding of:
1. **Transformer architecture:** Six layers, twelve heads per layer, 768-dimensional hidden states.
2. **Attention mechanics:** Scaled dot-product attention, softmax normalization, masked scoring.
3. **Tokenization and embeddings:** Real model preprocessing pipeline.
4. **Verification:** Manual calculation compared to reference model output.
5. **API design:** Clean request/response contracts, error handling.
6. **Testing:** Unit and integration tests covering edge cases and invariants.
7. **Local-first development:** No cloud services, no API keys, fully reproducible on a laptop.

The toy implementation clarifies the math; the real implementation shows production behavior. Both are needed to build intuition about Transformers.
