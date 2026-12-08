
import pandas as pd
from pathlib import Path

base = Path(__file__).parent

for variant in ["variant_A", "variant_B", "variant_C"]:
    file = base / variant / "ragas_scores.csv"

    print("\n", variant)

    df = pd.read_csv(file)

    metrics = [
        "faithfulness",
        "answer_relevancy",
        "llm_context_precision_with_reference",
        "context_recall",
    ]

    print("Average scores:")
    print(df[metrics].mean().round(3))

    print("\nMissing scores:")
    print(df[metrics].isna().sum())
