"""Match word labels with subwords.

The model cuts "marseille" into "mars" and "##eille", but we only have one label.
The first piece keeps it, the others get -100 and are ignored during training.
"""

IGNORE = -100


def align_labels(encoding, labels_per_sentence: list[list[int]]) -> list[list[int]]:
    return [
        align_sentence(encoding.word_ids(batch_index=rank), labels)
        for rank, labels in enumerate(labels_per_sentence)
    ]


def align_sentence(word_ids: list[int | None], labels: list[int]) -> list[int]:
    """`word_ids` gives the word each piece comes from, None for special tokens."""
    aligned: list[int] = []
    previous = None

    for word_id in word_ids:
        is_first_piece = word_id is not None and word_id != previous
        aligned.append(labels[word_id] if is_first_piece else IGNORE)
        previous = word_id

    return aligned
