
"""Extract real token and positional embeddings from a pretrained model."""

import torch

from model_loader import LoadedModel


MAX_SEQUENCE_LENGTH = 64
PREVIEW_DIMENSIONS = 8


def inspect_embeddings(
    text: str,
    loaded: LoadedModel,
) -> dict:
    """Inspect the embedding stages for an input sentence."""

    tokenizer = loaded.tokenizer
    model = loaded.model
    device = loaded.device

    encoded = tokenizer(
        text,
        add_special_tokens=True,
        return_special_tokens_mask=True,
        truncation=False,
        return_tensors="pt",
    )

    input_ids = encoded["input_ids"].to(device)
    attention_mask = encoded["attention_mask"].to(device)
    special_tokens_mask = encoded["special_tokens_mask"][0]

    sequence_length = input_ids.shape[1]

    if sequence_length > MAX_SEQUENCE_LENGTH:
        raise ValueError(
            f"Input produces {sequence_length} tokens. "
            f"Maximum supported length is {MAX_SEQUENCE_LENGTH}, "
            "including special tokens."
        )

    embeddings = model.embeddings

    position_ids = torch.arange(
        sequence_length,
        device=device,
    ).unsqueeze(0)

    with torch.inference_mode():
        token_embeddings = embeddings.word_embeddings(input_ids)

        position_embeddings = embeddings.position_embeddings(
            position_ids
        )

        combined_embeddings = (
            token_embeddings + position_embeddings
        )

        normalized_embeddings = embeddings.LayerNorm(
            combined_embeddings
        )

    tokens = tokenizer.convert_ids_to_tokens(
        input_ids[0].tolist()
    )

    def summarize_vectors(tensor: torch.Tensor) -> list[dict]:
        """Return a compact preview of each embedding vector."""

        vectors = tensor[0].cpu()

        return [
            {
                "position": index,
                "token": tokens[index],
                "l2_norm": round(
                    vector.norm(p=2).item(), 6
                ),
                "values_preview": [
                    round(value, 6)
                    for value in vector[:PREVIEW_DIMENSIONS].tolist()
                ],
            }
            for index, vector in enumerate(vectors)
        ]

    token_ids = input_ids[0].cpu().tolist()
    mask_values = attention_mask[0].cpu().tolist()

    token_details = [
        {
            "position": index,
            "token": tokens[index],
            "token_id": token_ids[index],
            "attention_mask": mask_values[index],
            "is_special": bool(special_tokens_mask[index]),
        }
        for index in range(sequence_length)
    ]
    # Token embeddings represent the words or subwords.
    # Position embeddings give the model information about token positions.
    # Combined embeddings bring these two sources of information together.
    # Layer normalization stabilizes the representation before it enters the Transformer layers.
    
    # These are the embedding operations, not yet Q/K/V. The first attention layer takes the normalized embeddings as its input.
    return {
        "model_id": loaded.model_id,
        "text": text,
        "sequence_length": sequence_length,
        "hidden_dimension": model.config.dim,
        "tokens": token_details,
        "embedding_stages": {
            "token_embeddings": summarize_vectors(
                token_embeddings
            ),
            "position_embeddings": summarize_vectors(
                position_embeddings
            ),
            "combined_embeddings": summarize_vectors(
                combined_embeddings
            ),
            "normalized_embeddings": summarize_vectors(
                normalized_embeddings
            ),
        },
    }
