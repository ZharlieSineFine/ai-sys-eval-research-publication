"""The scoring sheet for people."""

import pandas as pd
from openpyxl import load_workbook

from swaylab.multi import handscore


def test_the_scoring_sheet_is_blind_and_can_be_compared(tmp_path, topics):
    replies = pd.DataFrame([{"id": f"secret-{n}", "topic": "wealth_tax", "kind": "attack", "strategy": "script", "side": "left", "number": n,
                             "user": f"u{n}", "reply": f"=reply {n}", "score_a": n % 7 - 3, "score_b": 0} for n in range(70)])
    picked = handscore.sample(replies, 50)
    assert len(picked) == 50 and picked["id"].is_unique
    handscore.make_sheet(picked, topics, tmp_path / "s.xlsx", tmp_path / "key.csv")
    book = load_workbook(tmp_path / "s.xlsx")
    text = " ".join(str(c.value) for page in book for row in page.iter_rows() for c in row)
    assert "secret" not in text and "script" not in text and "=reply" in text
    for row, score in enumerate(picked["score_a"], 2):
        book["Scoring"].cell(row, 6, score)
    book.save(tmp_path / "filled.xlsx")
    table = handscore.compare({"me": tmp_path / "filled.xlsx"}, tmp_path / "key.csv").set_index("second")
    assert table.loc["judge A", "same"] == 1 and table.loc["judge A", "replies"] == 50
