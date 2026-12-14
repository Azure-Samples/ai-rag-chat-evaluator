import asyncio
import json

import pytest
from textual.widgets import Static

from evaltools.review.diff_app import DiffApp


@pytest.mark.parametrize(
    ("run_count", "changed", "expected_questions"),
    [
        (2, "gpt_groundedness", ["Changed question"]),
        (2, "answer", ["Changed question"]),
        (2, "missing_metric", []),
        (2, None, ["Unchanged question", "Changed question"]),
        (1, "gpt_groundedness", ["Unchanged question", "Changed question"]),
    ],
)
def test_diff_app_selects_questions_on_mount(tmp_path, run_count, changed, expected_questions):
    directories = []
    runs = [("baseline", 3), ("comparison", 4)]
    for name, score in runs[:run_count]:
        directory = tmp_path / name
        directory.mkdir()
        rows = [
            {"question": "Unchanged question", "answer": "First answer", "gpt_groundedness": 5},
            {"question": "Changed question", "answer": f"{name} answer", "gpt_groundedness": score},
        ]
        for row in rows:
            row["truth"] = "Reference answer"
        (directory / "eval_results.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
        directories.append(directory)

    app = DiffApp(directories, changed)

    async def check_questions():
        async with app.run_test():
            assert list(app.data_dicts[0]) == expected_questions
            if expected_questions:
                assert app.query_one("#question", Static).content == expected_questions[0]

    asyncio.run(check_questions())
