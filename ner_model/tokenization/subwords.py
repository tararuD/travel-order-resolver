from transformers import AutoTokenizer

from ner_model.config import BASE_MODEL, MAX_LENGTH


def load_tokenizer(model_name: str = BASE_MODEL):
    return AutoTokenizer.from_pretrained(model_name)


def encode(tokenizer, sentences: list[list[str]]):
    """Turn sentences, already split into words, into numbers for the model."""
    return tokenizer(
        sentences,
        is_split_into_words=True,
        truncation=True,
        max_length=MAX_LENGTH,
    )
