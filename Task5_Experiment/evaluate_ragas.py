
import json
from pathlib import Path

import pandas as pd

from ragas.run_config import RunConfig
from ragas import EvaluationDataset, evaluate
from ragas.metrics import (
    Faithfulness,
    ResponseRelevancy,
    LLMContextPrecisionWithReference,
    LLMContextRecall,
)
from ragas.llms import LangchainLLMWrapper
from ragas.embeddings import LangchainEmbeddingsWrapper
from langchain_ollama import ChatOllama, OllamaEmbeddings


BASE_DIR = Path(__file__).parent
VARIANTS = ["variant_A", "variant_B", "variant_C"]

judge_llm = LangchainLLMWrapper(
    ChatOllama(
        model="qwen2.5:3b",
        temperature=0,
        base_url="http://localhost:11434",
        timeout=600,
        num_predict=256,
    )
)

judge_embeddings = LangchainEmbeddingsWrapper(
    OllamaEmbeddings(
        model="nomic-embed-text:latest",
        base_url="http://localhost:11434",
    )
)

metric_configs = [
    ("faithfulness", Faithfulness),
    ("answer_relevancy", ResponseRelevancy),
    ("llm_context_precision_with_reference", LLMContextPrecisionWithReference),
    ("context_recall", LLMContextRecall),
]

for variant in VARIANTS:
    print(f"\nEvaluating {variant}...")

    folder = BASE_DIR / variant

    with open(folder / "results.json", "r", encoding="utf-8") as file:
        records = json.load(file)

    if len(records) != 30:
        raise ValueError(f"{variant} must contain 30 records.")

    score_file = folder / "ragas_scores.csv"

    if score_file.exists():
        scores = pd.read_csv(score_file)
    else:
        scores = pd.DataFrame(index=range(30))

    if len(scores) != 30:
        raise ValueError(f"{variant} score CSV must contain 30 rows.")

    for column, _ in metric_configs:
        if column not in scores.columns:
            scores[column] = float("nan")

    samples = []

    for item in records:
        contexts = item["contexts"]

        if isinstance(contexts, str):
            contexts = [contexts]

        samples.append({
            "user_input": item["question"],
            "response": item["answer"],
            "retrieved_contexts": contexts,
            "reference": item["ground_truth"],
        })

    for column, metric_class in metric_configs:

        missing_indices = [
            i for i in range(30)
            if pd.isna(scores.loc[i, column])
        ]

        if not missing_indices:
            print(f"{column}: already complete. Skipping.")
            continue

        print(f"\n{column}: {len(missing_indices)} missing scores.")

        # Process only 5 questions at a time
        for start in range(0, len(missing_indices), 5):
            batch_indices = missing_indices[start:start + 5]
            batch_samples = [samples[i] for i in batch_indices]

            dataset = EvaluationDataset.from_list(batch_samples)

            try:
                result = evaluate(
                    dataset=dataset,
                    metrics=[metric_class()],
                    llm=judge_llm,
                    embeddings=judge_embeddings,
                    run_config=RunConfig(
                        max_workers=1,
                        timeout=600,
                        max_retries=3,
                    ),
                )

                result_df = result.to_pandas()

                if column not in result_df.columns:
                    print(f"WARNING: {column} not returned.")
                    continue

                for position, original_index in enumerate(batch_indices):
                    value = result_df.iloc[position][column]

                    if pd.notna(value):
                        scores.loc[original_index, column] = value

                scores.to_csv(score_file, index=False)

                print(
                    f"Saved {column}: "
                    f"{start + len(batch_indices)}/{len(missing_indices)}"
                )

            except Exception as error:
                print(f"Batch failed for {column}: {error}")

    scores.to_csv(score_file, index=False)

    print(f"\n{variant} saved successfully.")
    print(scores[
        [column for column, _ in metric_configs]
    ].mean().round(3))

print("\nMissing-score evaluation finished.")
