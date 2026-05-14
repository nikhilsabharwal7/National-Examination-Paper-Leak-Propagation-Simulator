import pandas as pd
from typing import List, Dict


def build_history_csv(history: List[Dict[str, int]], scenario: str) -> str:
    rows = []
    for day, state_counts in enumerate(history):
        row = {"Day": day, "Scenario": scenario}
        row.update(state_counts)
        rows.append(row)
    df = pd.DataFrame(rows)
    return df.to_csv(index=False)
