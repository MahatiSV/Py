
"""Inspect actual multi-head self-attention in pretrained DistilBERT."""

import torch

from model_loader import LoadedModel


MAX_SEQUENCE_LENGTH = 64
PREVIEW_DIMENSIONS = 8


def _split_heads(
    tensor: torch.Tensor,
    num_heads: int,
) -> torch.Tensor:
    """Reshape [batch, sequence, hidden] into [batch, heads, sequence, head_dim]."""

    batch_size, sequence_length, hidden_size = tensor.shape
    head_dim = hidden_size // num_heads

    return (
        tensor.reshape(
            batch_size,
            sequence_length,
            num_heads,
            head_dim,
        )
        .transpose(1, 2)
    )


def _vector_preview(tensor: torch.Tensor) -> list[dict]:
    """Create compact previews of token vectors."""

    vectors = tensor[0].cpu()

    return [
        {
            "position": index,
            "l2_norm": round(vector.norm().item(), 6),
            "values_preview": [
                round(value, 6)
                for value in vector[:PREVIEW_DIMENSIONS].tolist()
            ],
        }
        for index, vector in enumerate(vectors)
    ]


def _matrix_to_list(tensor: torch.Tensor) -> list[list[float]]:
    """Convert a 2D tensor into rounded JSON-compatible values."""

    return [
        [round(value, 6) for value in row]
        for row in tensor.cpu().tolist()
    ]


def inspect_real_attention(
    text: str,
    loaded: LoadedModel,
    layer_index: int = 0,
    head_index: int = 0,
) -> dict:
    """Extract and calculate real attention for one selected head."""

    model = loaded.model
    tokenizer = loaded.tokenizer
    device = loaded.device

    config = model.config
    num_layers = config.n_layers
    num_heads = config.n_heads
    hidden_size = config.dim
    head_dim = hidden_size // num_heads

    if not 0 <= layer_index < num_layers:
        raise ValueError(
            f"Layer index must be between 0 and {num_layers - 1}."
        )

    if not 0 <= head_index < num_heads:
        raise ValueError(
            f"Head index must be between 0 and {num_heads - 1}."
        )

    encoded = tokenizer(
        text,
        add_special_tokens=True,
        truncation=False,
        return_tensors="pt",
    )

    sequence_length = encoded["input_ids"].shape[1]

    if sequence_length > MAX_SEQUENCE_LENGTH:
        raise ValueError(
            f"Input produces {sequence_length} tokens. "
            f"Maximum supported length is {MAX_SEQUENCE_LENGTH}."
        )

    input_ids = encoded["input_ids"].to(device)
    attention_mask = encoded["attention_mask"].to(device)

    layer = model.transformer.layer[layer_index]
    attention = layer.attention

    with torch.inference_mode():
        # Actual output of DistilBERT's embedding module.
        hidden_states = model.embeddings(input_ids)

        # Extract actual learned pretrained linear projections.
        # These are learned nn.Linear layers inside DistilBERT.
        query = _split_heads(
            attention.q_lin(hidden_states),
            num_heads,
        )
        key = _split_heads(
            attention.k_lin(hidden_states),
            num_heads,
        )
        value = _split_heads(
            attention.v_lin(hidden_states),
            num_heads,
        )

        # Scaled dot-product attention.
        raw_scores = torch.matmul(
            query,
            key.transpose(-2, -1),
        )

        scaled_scores = raw_scores / (head_dim ** 0.5)

        # Mask padding positions as keys.
        key_mask = attention_mask[:, None, None, :].bool()

        masked_scores = scaled_scores.masked_fill(
            ~key_mask,
            torch.finfo(scaled_scores.dtype).min,
        )

        attention_weights = torch.softmax(
            masked_scores,
            dim=-1,
        )

        
        # Weighted aggregation of value vectors for every head.
        all_head_context = torch.matmul(
            attention_weights,
            value,
        )

        # Extract the context vectors for the selected head.
        head_context = all_head_context[:, head_index]

        # Concatenate all attention heads.
        concatenated_heads = (
            all_head_context.transpose(1, 2)
            .contiguous()
            .reshape(1, sequence_length, hidden_size)
        )

        # Apply DistilBERT's learned output projection.
        multi_head_output = attention.out_lin(
            concatenated_heads
        )


        # Independently ask the pretrained model for its attention weights.
        reference_output = model(
            input_ids=input_ids,
            attention_mask=attention_mask,
            output_attentions=True,
            return_dict=True,
        )

        reference_weights = reference_output.attentions[layer_index]

        max_attention_difference = (
            attention_weights - reference_weights
        ).abs().max().item()

    tokens = tokenizer.convert_ids_to_tokens(
        input_ids[0].cpu().tolist()
    )

    selected_query = query[0, head_index]
    selected_key = key[0, head_index]
    selected_value = value[0, head_index]
    selected_raw_scores = raw_scores[0, head_index]
    selected_scaled_scores = scaled_scores[0, head_index]
    selected_weights = attention_weights[0, head_index]
    selected_context = head_context[0]

    return {
        "model_id": loaded.model_id,
        "layer_index": layer_index,
        "head_index": head_index,
        "num_layers": num_layers,
        "num_heads": num_heads,
        "hidden_dimension": hidden_size,
        "head_dimension": head_dim,
        "sequence_length": sequence_length,
        "tokens": tokens,
        "query": _vector_preview(selected_query.unsqueeze(0)),
        "key": _vector_preview(selected_key.unsqueeze(0)),
        "value": _vector_preview(selected_value.unsqueeze(0)),
        "raw_scores": _matrix_to_list(selected_raw_scores),
        "scaled_scores": _matrix_to_list(selected_scaled_scores),
        "attention_weights": _matrix_to_list(selected_weights),
        "head_context": _vector_preview(selected_context.unsqueeze(0)),
        "multi_head_output": _vector_preview(
            multi_head_output
        ),
        "verification": {
            "max_attention_difference": round(
                max_attention_difference, 8
            ),
        },
    }
