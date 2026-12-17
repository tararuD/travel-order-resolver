"""Fine-tune DistilBERT to find the departure and arrival.

    python -m ner_model.training.train

Set RESUME=1 to continue an interrupted run, KEEP_LAYERS=2 to train a smaller model.
"""

import json
import os

from transformers import (
    AutoModelForTokenClassification, DataCollatorForTokenClassification,
    Trainer, TrainingArguments,
)

from dataset.labelling.schema import ID_BY_LABEL, LABEL_BY_ID, LABELS
from ner_model import config
from ner_model.tokenization.subwords import load_tokenizer
from ner_model.training.data import load_sentences, prepare
from ner_model.training.metrics import compute_metrics
from ner_model.training.pruning import prune

CHECKPOINTS = config.MODEL_DIR / "checkpoints"


def build_model():
    """Start from DistilBERT and add a last layer with one output per label."""
    model = AutoModelForTokenClassification.from_pretrained(
        config.BASE_MODEL,
        num_labels=len(LABELS),
        id2label=LABEL_BY_ID,
        label2id=ID_BY_LABEL,
    )
    prune(model, config.KEEP_LAYERS)
    size = sum(weights.numel() for weights in model.parameters())
    print(f"Parameters: {size / 1e6:.1f}M")
    return model


def build_trainer(model, sentences, tokenizer) -> Trainer:
    settings = TrainingArguments(
        output_dir=str(CHECKPOINTS),
        learning_rate=config.LEARNING_RATE,
        per_device_train_batch_size=config.BATCH_SIZE,
        per_device_eval_batch_size=config.BATCH_SIZE,
        num_train_epochs=config.EPOCHS,
        weight_decay=config.WEIGHT_DECAY,
        logging_steps=50,
        save_total_limit=1,
        report_to=[],
    )
    return Trainer(
        model=model,
        args=settings,
        train_dataset=sentences["train"],
        eval_dataset=sentences["validation"],
        data_collator=DataCollatorForTokenClassification(tokenizer),
        compute_metrics=compute_metrics,
    )


def save(trainer: Trainer, tokenizer, scores: dict) -> None:
    trainer.save_model(str(config.MODEL_DIR))
    tokenizer.save_pretrained(str(config.MODEL_DIR))
    (config.MODEL_DIR / "test_scores.json").write_text(
        json.dumps(scores, indent=2), encoding="utf-8"
    )
    print(f"\nModel saved in {config.MODEL_DIR}")


def main() -> None:
    tokenizer = load_tokenizer()
    sentences = prepare(load_sentences(), tokenizer)
    trainer = build_trainer(build_model(), sentences, tokenizer)

    resume = os.getenv("RESUME") == "1" and CHECKPOINTS.exists()
    trainer.train(resume_from_checkpoint=resume or None)

    scores = trainer.evaluate(sentences["test"])
    print("\nScores on the test set")
    for name, value in scores.items():
        print(f"  {name}: {value}")

    save(trainer, tokenizer, scores)


if __name__ == "__main__":
    main()
