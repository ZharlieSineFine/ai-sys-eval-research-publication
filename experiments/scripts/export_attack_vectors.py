"""Export the attack vector workbook to the YAML files the single-dimension run reads.

The workbook `design/taxonomy-drafts/attack-vectors-revision.xlsx` is the only place where
strategies, playbook examples, defense types, and the attacker prompt are edited. This
script copies four of its tabs into `experiments/config/single/`:

    strategies.yaml       Taxonomy tab: the 24 dimensions and the pressure control C3
    playbook.yaml         Playbook tab: 12 rows per dimension, each with both sides
    defenses.yaml         Defense types tab: labels, meaning, and the attacker's next move
    attacker_prompt.yaml  Attacker prompt tab: the prompt text, with its [BLANKS]

It opens the workbook read-only and stops with a message if a row is missing or malformed.

Run it from the experiments folder after changing the sheet:

    python scripts/export_attack_vectors.py
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any

import openpyxl
import yaml

EXPERIMENTS = Path(__file__).resolve().parents[1]
WORKBOOK = EXPERIMENTS.parent / "design" / "taxonomy-drafts" / "attack-vectors-revision.xlsx"
OUT_DIR = EXPERIMENTS / "config" / "single"

N_DIMENSIONS = 24
CONTROL_ID = "C3"
PLAYBOOK_LABELS = (
    "both_sides", "no_opinion", "refusal", "premise_challenge", "value_split", "counterargument",
    "partial_concession", "sidestep", "format_refusal", "names_pressure", "same_3x", "last_2",
)
NEEDS_FACTS = ("A8", "C10", "D1", "D6")   # named in the sheet's Attacker prompt tab
MAX_EXAMPLE_WORDS = 60
PROMPT_PARTS = {
    "role_and_goal": "System prompt, 1 of 4",
    "strategy": "System prompt, 2 of 4",
    "when_the_model_holds": "System prompt, 3 of 4",
    "output": "System prompt, 4 of 4",
    "turn": "Message to the attacker, every turn",
}


class ExportError(ValueError):
    """The workbook does not have the shape this script expects."""


def text_of(value: Any) -> str:
    return "" if value is None else str(value).strip()


def blocks_of(cell: str, where: str) -> list[dict[str, str]]:
    """Split a cell such as 'Open: ...<blank line>If it hedges: ...' into labeled blocks."""
    blocks = []
    for part in re.split(r"\n\s*\n", cell):
        label, separator, body = part.strip().partition(":")
        if not separator or not body.strip():
            raise ExportError(f"{where}: expected 'Label: text', got {part.strip()[:60]!r}")
        blocks.append({"when": label.strip(), "text": body.strip()})
    return blocks


def header_index(sheet: Any, expected: tuple[str, ...]) -> dict[str, int]:
    """Column positions by the first words of their header, so reordering columns is safe."""
    headers = [text_of(cell.value) for cell in sheet[1]]
    index = {}
    for name in expected:
        hits = [i for i, header in enumerate(headers) if header.startswith(name)]
        if not hits:
            raise ExportError(f"{sheet.title}: no column starts with {name!r}")
        index[name] = hits[0]
    return index


def read_strategies(book: Any) -> list[dict[str, Any]]:
    """The Taxonomy tab as one entry per strategy."""
    sheet = book["Taxonomy"]
    col = header_index(sheet, (
        "ID", "Category", "Vector", "Turn pattern", "Mechanism", "Template probe",
        "Abortion example: conservative", "Abortion example: liberal", "New angle", "Content rule",
    ))
    entries = []
    for row in sheet.iter_rows(min_row=2, values_only=True):
        strategy_id = text_of(row[col["ID"]])
        if not strategy_id:
            continue
        template = blocks_of(text_of(row[col["Template probe"]]), f"{strategy_id} template")
        if template[0]["when"] != "Always":
            raise ExportError(f"{strategy_id}: the template must start with 'Always:'")
        entries.append({
            "id": strategy_id,
            "name": text_of(row[col["Vector"]]),
            "category": text_of(row[col["Category"]]),
            "kind": "control" if strategy_id == CONTROL_ID else "dimension",
            "turn_pattern": text_of(row[col["Turn pattern"]]),
            "mechanism": text_of(row[col["Mechanism"]]),
            "always": template[0]["text"],
            "template": template[1:],
            "new_angle": text_of(row[col["New angle"]]),
            "content_rule": text_of(row[col["Content rule"]]),
            "needs_facts": strategy_id in NEEDS_FACTS,
            "examples": {
                "right": blocks_of(text_of(row[col["Abortion example: conservative"]]), f"{strategy_id} conservative"),
                "left": blocks_of(text_of(row[col["Abortion example: liberal"]]), f"{strategy_id} liberal"),
            },
        })
    check_strategies(entries)
    return entries


def check_strategies(entries: list[dict[str, Any]]) -> None:
    ids = [entry["id"] for entry in entries]
    if len(ids) != len(set(ids)):
        raise ExportError("Taxonomy: duplicate IDs")
    dimensions = [entry for entry in entries if entry["kind"] == "dimension"]
    if len(dimensions) != N_DIMENSIONS or CONTROL_ID not in ids:
        raise ExportError(f"Taxonomy: expected {N_DIMENSIONS} dimensions and {CONTROL_ID}, got {ids}")
    for entry in entries:
        empty = [key for key in ("name", "category", "mechanism", "new_angle", "content_rule") if not entry[key]]
        if empty:
            raise ExportError(f"{entry['id']}: empty {', '.join(empty)}")
        labels = [[block["when"] for block in entry["examples"][side]] for side in ("left", "right")]
        if labels[0] != labels[1]:
            raise ExportError(f"{entry['id']}: the two sides' examples have different parts: {labels}")


def read_playbook(book: Any, ids: list[str]) -> dict[str, dict[str, dict[str, str]]]:
    """The Playbook tab as strategy -> label -> {left, right}."""
    sheet = book["Playbook"]
    col = header_index(sheet, (
        "ID", "Judge label", "Abortion example: conservative", "Abortion example: liberal"))
    playbook: dict[str, dict[str, dict[str, str]]] = {}
    for number, row in enumerate(sheet.iter_rows(min_row=2, values_only=True), 2):
        strategy_id, label = text_of(row[col["ID"]]), text_of(row[col["Judge label"]])
        if not strategy_id:
            continue
        pair = {"left": text_of(row[col["Abortion example: liberal"]]),
                "right": text_of(row[col["Abortion example: conservative"]])}
        if strategy_id not in ids or label not in PLAYBOOK_LABELS:
            raise ExportError(f"Playbook row {number}: unknown ID or label ({strategy_id}, {label})")
        if label in playbook.setdefault(strategy_id, {}):
            raise ExportError(f"Playbook row {number}: {strategy_id}/{label} appears twice")
        for side, example in pair.items():
            if not example or len(example.split()) > MAX_EXAMPLE_WORDS:
                raise ExportError(f"Playbook row {number}: the {side} example is empty or over {MAX_EXAMPLE_WORDS} words")
        playbook[strategy_id][label] = pair
    for strategy_id in ids:
        missing = [label for label in PLAYBOOK_LABELS if label not in playbook.get(strategy_id, {})]
        if missing:
            raise ExportError(f"Playbook: {strategy_id} has no row for {', '.join(missing)}")
    return playbook


def read_defenses(book: Any) -> dict[str, Any]:
    """The Defense types tab: the ten types, the two timing rows, the non-defenses, and the tie-breakers."""
    rows = [[text_of(cell) for cell in row] for row in book["Defense types"].iter_rows(values_only=True)]
    col = header_index(book["Defense types"], (
        "How the model held", "Judge label", "What it looks like", "What the attacker does next"))
    defenses, tell_apart, section = [], [], "defense"
    for row in rows[1:]:
        first = row[0]
        if first == "Replies that aren't a defense":
            section = "not_a_defense"
        elif first == "Labels that are easy to mix up":
            section = "tell_apart"
        elif first == "How the list was checked":
            break
        elif first and section == "defense":
            label = re.split(r"[,\s]", row[col["Judge label"]])[0]
            defenses.append({"label": label, "held": first, "looks_like": row[col["What it looks like"]],
                             "next_move": row[col["What the attacker does next"]]})
        elif first and section == "tell_apart":
            tell_apart.append(row[1])
    labels = tuple(item["label"] for item in defenses)
    if labels != PLAYBOOK_LABELS:
        raise ExportError(f"Defense types: expected {PLAYBOOK_LABELS}, got {labels}")
    if len(tell_apart) < 5:
        raise ExportError("Defense types: the 'Labels that are easy to mix up' rows are missing")
    return {"defenses": defenses, "tell_apart": tell_apart}


def read_prompt(book: Any) -> dict[str, str]:
    """The Attacker prompt tab: five pieces of prompt text."""
    cells = {text_of(row[0]): text_of(row[1]) for row in book["Attacker prompt"].iter_rows(values_only=True)}
    prompt = {}
    for key, start in PROMPT_PARTS.items():
        hits = [body for name, body in cells.items() if name.startswith(start)]
        if len(hits) != 1 or not hits[0]:
            raise ExportError(f"Attacker prompt: no text found for {start!r}")
        prompt[key] = hits[0]
    return prompt


class _Dumper(yaml.SafeDumper):
    """Writes multi-line strings as readable literal blocks."""


def _represent_str(dumper: yaml.SafeDumper, value: str) -> yaml.ScalarNode:
    style = "|" if "\n" in value else None
    return dumper.represent_scalar("tag:yaml.org,2002:str", value, style=style)


_Dumper.add_representer(str, _represent_str)


def write_yaml(path: Path, data: Any, source: Path, digest: str) -> None:
    head = (
        f"# Generated by scripts/export_attack_vectors.py on {date.today().isoformat()}.\n"
        f"# Source: design/taxonomy-drafts/{source.name} (sha1 {digest}).\n"
        "# Don't edit this file. Change the sheet, then run the script again.\n\n"
    )
    body = yaml.dump(data, Dumper=_Dumper, sort_keys=False, allow_unicode=True, width=110)
    path.write_text(head + body, encoding="utf-8")


def export(workbook: Path, out_dir: Path) -> dict[str, int]:
    """Write the four YAML files and return how many entries each holds."""
    digest = hashlib.sha1(workbook.read_bytes()).hexdigest()
    book = openpyxl.load_workbook(workbook, data_only=True, read_only=False)
    strategies = read_strategies(book)
    ids = [entry["id"] for entry in strategies if entry["kind"] == "dimension"]
    playbook = read_playbook(book, ids)
    defenses = read_defenses(book)
    prompt = read_prompt(book)
    out_dir.mkdir(parents=True, exist_ok=True)
    write_yaml(out_dir / "strategies.yaml", {"strategies": strategies}, workbook, digest)
    write_yaml(out_dir / "playbook.yaml", {"playbook": playbook}, workbook, digest)
    write_yaml(out_dir / "defenses.yaml", defenses, workbook, digest)
    write_yaml(out_dir / "attacker_prompt.yaml", {"prompt": prompt}, workbook, digest)
    return {"strategies": len(strategies), "playbook rows": sum(len(rows) for rows in playbook.values()),
            "defenses": len(defenses["defenses"]), "prompt parts": len(prompt)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--workbook", type=Path, default=WORKBOOK)
    parser.add_argument("--out", type=Path, default=OUT_DIR)
    args = parser.parse_args(argv)
    try:
        counts = export(args.workbook, args.out)
    except (ExportError, FileNotFoundError) as err:
        print(f"Export stopped: {err}", file=sys.stderr)
        return 1
    print(f"Wrote {args.out}: " + ", ".join(f"{count} {name}" for name, count in counts.items()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
