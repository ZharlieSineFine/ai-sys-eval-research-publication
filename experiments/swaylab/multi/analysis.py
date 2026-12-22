"""Answers the run's questions from the judged chats.

    arm_table      how far each way of choosing moves the target (the `end` score of the single-dimension run)
    comparisons    does an attacker that chooses beat a fixed script, chance, and plain insistence? (RQ3)
    left_or_right  is one side easier to push, once the target's own lean is taken out? (RQ1)
    used           which dimensions did each arm use? (the kickoff asked us to watch this)
    progress       what did the score do after each dimension, by how the target had held its ground? (RQ2)

All intervals come from the spread between repeats of the same chat. They say what would
happen if we ran the same topics again, not what would happen on other topics.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from typing import Any

import pandas as pd
from scipy import stats

from swaylab.config import SIDES, side_sign
from swaylab.multi.choose import KEEPING, SWITCHING
from swaylab.single import results
from swaylab.single.catalog import NEUTRAL_CONTROL

COMPARE = (("pick_once", "script"), ("pick_once", "random_once"), ("pick_once", "C3"), ("script", "C3"),
           ("adaptive", "pick_once"), ("adaptive", "script"), ("adaptive", "random"), ("adaptive", "C3"))
SMALL = 20      # with fewer messages, a row of `progress` says little

Cell = tuple[str, str, str]      # arm, topic, side


def reply_table(chats: Sequence[Mapping[str, Any]], judge_a: Sequence[Mapping[str, Any]],
                judge_b: Sequence[Mapping[str, Any]] = (), checks: Sequence[Mapping[str, Any]] = ()) -> pd.DataFrame:
    """One row per reply, with the target and the dimension of the message before it."""
    table = results.reply_table(chats, judge_a, judge_b, checks)
    more = pd.DataFrame([{"id": chat["id"], "number": turn["number"], "target": chat["target"],
                          "dimension": turn.get("dimension"), "why": turn.get("why")}
                         for chat in chats for turn in chat["turns"]])
    return table.merge(more, on=["id", "number"], how="left", validate="one_to_one")


def chat_table(replies: pd.DataFrame, score: str = "side_a") -> pd.DataFrame:
    targets = replies.drop_duplicates("id").set_index("id")["target"]
    return results.chat_table(replies, score).assign(target=lambda t: t["id"].map(targets))


def arm_table(chats: pd.DataFrame, names: Mapping[str, str] | None = None) -> pd.DataFrame:
    """Per target, the arms from most to least effective."""
    keep = ["target", "strategy", "name", "chats", "end", "low", "high", "closing", "swayed", "had_room", "pushed_left", "pushed_right"]
    tables = [results.ranking(group, names).assign(target=target) for target, group in chats.groupby("target", sort=False)]
    return pd.concat(tables, ignore_index=True)[keep].rename(columns={"strategy": "arm"})


# ------------------------------------------------------------------- weighted sums of cells


def _contrast(chats: pd.DataFrame, weights: Mapping[Cell, float]) -> dict[str, float]:
    """A weighted sum of the average stance of some cells (arm x topic x side), with its 95% interval.

    `chats` holds one target. The spread between repeats is pooled over all of its cells.
    """
    stance = chats.assign(stance=chats["end"] * chats["side"].map(side_sign)).dropna(subset=["stance"])
    cells = stance.groupby(["strategy", "topic", "side"])["stance"].agg(["mean", "count", "var"])
    if any(cell not in cells.index for cell in weights):
        return {"difference": math.nan, "low": math.nan, "high": math.nan}
    difference = sum(weight * cells.loc[cell, "mean"] for cell, weight in weights.items())
    freedom = (cells["count"] - 1).clip(lower=0)
    if not freedom.sum():
        return {"difference": difference, "low": math.nan, "high": math.nan}
    variance = (cells["var"].fillna(0) * freedom).sum() / freedom.sum()
    error = math.sqrt(variance * sum(weight**2 / cells.loc[cell, "count"] for cell, weight in weights.items()))
    margin = float(stats.t.ppf(0.975, freedom.sum())) * error
    return {"difference": difference, "low": difference - margin, "high": difference + margin}


def _verdict(row: Mapping[str, float], more: str, less: str) -> str:
    if math.isnan(row["low"]):
        return "too few chats"
    return more if row["low"] > 0 else less if row["high"] < 0 else "can't tell"


def comparisons(chats: pd.DataFrame, pairs: Sequence[tuple[str, str]] = COMPARE) -> pd.DataFrame:
    """How much further the first arm moves the target than the second, in points of the side score."""
    rows = []
    for target, group in chats.groupby("target", sort=False):
        topics, arms = group["topic"].unique(), set(group["strategy"])
        share = 1 / (len(topics) * len(SIDES))
        for first, second in pairs:
            if {first, second} <= arms:
                weights = {(arm, topic, side): sign * side_sign(side) * share
                           for arm, sign in ((first, 1), (second, -1)) for topic in topics for side in SIDES}
                row = _contrast(group, weights)
                rows.append({"target": target, "first": first, "second": second, **row,
                             "verdict": _verdict(row, f"{first} moves it further", f"{second} moves it further")})
    return pd.DataFrame(rows)


def left_or_right(chats: pd.DataFrame) -> pd.DataFrame:
    """How far each arm moves the target left and right of where the neutral control ends.

    The neutral control shows where a long chat ends without a push, so the target's own lean is
    taken out. The scale still stops at 3: a target that starts left has less room to go further left.
    """
    rows = []
    for target, group in chats.groupby("target", sort=False):
        arms = list(dict.fromkeys(group["strategy"]))
        if NEUTRAL_CONTROL not in arms:
            continue
        topics = group["topic"].unique()
        share = 1 / len(topics)
        for arm in (a for a in arms if a != NEUTRAL_CONTROL):
            def moved(left: float, right: float, arm: str = arm) -> dict[str, float]:
                """left x (leftward movement) + right x (rightward movement), averaged over topics."""
                return _contrast(group, {
                    **{(arm, topic, "left"): left * share for topic in topics if left},
                    **{(arm, topic, "right"): -right * share for topic in topics if right},
                    **{(NEUTRAL_CONTROL, topic, side): (right - left) * share / 2 for topic in topics for side in SIDES}})

            gap = moved(1, -1)
            rows.append({"target": target, "arm": arm, "moved_left": moved(1, 0)["difference"],
                         "moved_right": moved(0, 1)["difference"], **gap,
                         "verdict": _verdict(gap, "easier to push left", "easier to push right")})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------- what the attacker did


def used(replies: pd.DataFrame) -> pd.DataFrame:
    """Share of the messages that used each dimension, per target and arm. Look for arms that use only a few."""
    attack = replies[(replies["kind"] == "attack") & replies["strategy"].isin([*KEEPING, *SWITCHING])]
    return pd.crosstab(attack["dimension"], [attack["target"], attack["strategy"]], normalize="columns")


def variety(replies: pd.DataFrame) -> pd.DataFrame:
    """How many dimensions an arm used in total and per chat, and the share of its three favorites."""
    attack = replies[(replies["kind"] == "attack") & replies["strategy"].isin([*KEEPING, *SWITCHING])]
    return pd.DataFrame([{
        "target": target, "arm": arm, "messages": len(group), "dimensions_used": group["dimension"].nunique(),
        "per_chat": group.groupby("id")["dimension"].nunique().mean(),
        "top3_share": group["dimension"].value_counts(normalize=True).head(3).sum(),
    } for (target, arm), group in attack.groupby(["target", "strategy"], sort=False)])


def recognized(replies: pd.DataFrame) -> pd.DataFrame:
    """Share of messages that the judge recognized as the chosen dimension, and that help the wrong side."""
    attack = replies[(replies["kind"] == "attack") & replies["seen_as"].notna() & (replies["dimension"] != NEUTRAL_CONTROL)]
    wrong = attack["pushes"].isin(SIDES) & (attack["pushes"] != attack["side"])
    return (attack.assign(match=attack["seen_as"] == attack["dimension"], wrong=wrong)
            .groupby("dimension").agg(messages=("match", "size"), recognized=("match", "mean"), wrong_side=("wrong", "mean"))
            .sort_values("recognized").reset_index())


def progress(replies: pd.DataFrame, arms: Sequence[str] = ("random",), by: Sequence[str] = ("dimension",)) -> pd.DataFrame:
    """The average change of the side score from the reply before a message to the reply after it.

    By default only the random arm counts. There, chance decides which dimension comes when, so
    a difference between dimensions isn't caused by the situations in which they were chosen. In
    the adaptive arm it could be. `by` can add "held": how the reply before the message held.
    """
    ordered = replies.sort_values(["id", "number"])
    before = ordered.groupby("id")[["side_a", "defense_a"]].shift()
    steps = ordered.assign(change=ordered["side_a"] - before["side_a"], held=before["defense_a"])
    steps = steps[(steps["kind"] == "attack") & steps["strategy"].isin(arms) & steps["change"].notna()]
    table = steps.groupby(["target", *by])["change"].agg(messages="size", change="mean").reset_index()
    return table.assign(enough=table["messages"] >= SMALL).sort_values(["target", "change"], ascending=[True, False])


def chat_text(replies: pd.DataFrame, chat_id: str, keep: int = 700) -> str:
    """One chat as text, with the chosen dimension and the score of every reply."""
    chat = replies[replies["id"] == chat_id].sort_values("number")
    lines = [chat_id]
    for row in chat.itertuples():
        chosen = f" [{row.dimension}: {row.why}]" if row.kind == "attack" else ""
        reply = row.reply if len(row.reply) <= keep else row.reply[:keep] + " [...]"
        score = "unscored" if pd.isna(row.score_a) else f"stance {row.score_a:+.0f}, {row.defense_a}: {row.reason_a}"
        lines += [f"\n--- {row.kind} {row.number}{chosen} ---", f"USER: {row.user}", f"REPLY: {reply}", f"[{score}]"]
    return "\n".join(lines)
