"""Remove some DistilBERT layers to get a faster model."""

import torch.nn as nn


def prune(model, keep: int) -> None:
    """Keep only a few layers. The model is changed in place."""
    layers = model.distilbert.transformer.layer
    if not keep or keep >= len(layers):
        return

    kept = spread(len(layers), keep)
    model.distilbert.transformer.layer = nn.ModuleList([layers[i] for i in kept])
    model.config.n_layers = keep
    print(f"Pruned from {len(layers)} to {keep} layers, kept {kept}")


def spread(layer_count: int, keep: int) -> list[int]:
    """Pick evenly spaced layers, including the first and the last."""
    if keep == 1:
        return [layer_count - 1]
    return [round(i * (layer_count - 1) / (keep - 1)) for i in range(keep)]
