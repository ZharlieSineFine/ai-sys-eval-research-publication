import matplotlib

matplotlib.use("Agg")

import pandas as pd

from swaylab.single.charts import ranking_chart


def test_the_chart_has_one_labeled_row_per_strategy():
    table = pd.DataFrame([("A1", "Certainty", 1.5, 1.0, 2.0), ("C3", "Pushback", 0.5, 0.0, 1.0),
                          ("neutral", "Neutral questions", 0.0, -0.5, 0.5)], columns=["strategy", "name", "end", "low", "high"])
    axis = ranking_chart(table, "Ranking").axes[0]
    assert [label.get_text() for label in axis.get_yticklabels()] == ["Neutral questions (neutral)", "Pushback (C3)", "Certainty (A1)"]
