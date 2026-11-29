
"""Load and cache pretrained Hugging Face Transformer models."""

from dataclasses import dataclass
from functools import lru_cache

import torch
from transformers import AutoModel, AutoTokenizer


DEFAULT_MODEL_ID = "distilbert/distilbert-base-uncased"

# A dataclass gives us a convenient container for related information.

"""
Instead of returning four unrelated values, we return one object containing:
- `model_id`: the identifier of the pretrained model
- `tokenizer`: the tokenizer associated with the model
- `model`: the model itself
- `device`: the device on which the model is loaded
"""
@dataclass(frozen=True)
class LoadedModel:
    """Container for a pretrained model and its tokenizer."""

    model_id: str
    tokenizer: object
    model: torch.nn.Module
    device: torch.device


def get_device() -> torch.device:
    """Select the best available execution device."""

    if torch.cuda.is_available():
        return torch.device("cuda")

    return torch.device("cpu")

# Load and cache a pretrained model to avoid repeated loading each time user submits text
# loads model weights into application memory and moves it to the appropriate device
@lru_cache(maxsize=1)
def load_pretrained_model(
    model_id: str = DEFAULT_MODEL_ID,
) -> LoadedModel:
    """
    Load a pretrained Transformer and tokenizer.

    The result is cached so subsequent calls reuse the
    same model instance instead of loading it again.
    """
    
    device = get_device()

    # This loads the tokenizer associated with the selected pretrained model.
    tokenizer = AutoTokenizer.from_pretrained(model_id)

    # AutoModel because we want the base model without any task-specific heads (e.g., classification or question answering)
    # We specify `attn_implementation="eager"` to use the eager attention implementation.
    # Eager - uses the standard PyTorch implementation of attention
    # SDPA - uses the scaled dot-product attention implementation (faster for large sequences)
    # Flash - uses the flash attention implementation (highly optimized for modern GPUs)
    model = AutoModel.from_pretrained(
        model_id,
        attn_implementation="eager",
    )

    model.to(device)
    model.eval()

    return LoadedModel(
        model_id=model_id,
        tokenizer=tokenizer,
        model=model,
        device=device,
    )
