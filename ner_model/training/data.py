from datasets import DatasetDict, load_dataset

from dataset.convert_to_bio import BIO_FOLDER, PARTS
from ner_model.tokenization.alignment import align_labels
from ner_model.tokenization.subwords import encode


def load_sentences() -> DatasetDict:
    """Read the labelled sentences made by dataset/convert_to_bio.py."""
    files = {part: str(BIO_FOLDER / f"{part}.jsonl") for part in PARTS}
    return load_dataset("json", data_files=files)


def prepare(sentences: DatasetDict, tokenizer) -> DatasetDict:
    """Split into subwords and align the labels."""
    def prepare_batch(batch: dict) -> dict:
        encoding = encode(tokenizer, batch["tokens"])
        encoding["labels"] = align_labels(encoding, batch["ner_tags"])
        return encoding

    return sentences.map(
        prepare_batch, batched=True, remove_columns=sentences["train"].column_names
    )
