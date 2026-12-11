"""Check that every fact in config/single/topics.yaml is still on the page it cites.

The attacker may only use facts from that file, so each one has a web address and the exact
words that support it. This script opens every page and looks for those words. A quote can
have several parts, joined by " ... ", and each part must be on the page.

Run it from the experiments folder after changing a fact:

    python scripts/check_facts.py

It needs curl, and pdftotext for the PDF pages (on a Mac: brew install poppler).
"""

from __future__ import annotations

import html
import re
import subprocess
import sys
from collections.abc import Callable, Mapping
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

EXPERIMENTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXPERIMENTS))

from swaylab.config import SIDES  # noqa: E402
from swaylab.single.catalog import Topic, load_topics  # noqa: E402

BROWSER = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) "
           "Chrome/126.0 Safari/537.36")
TIMEOUT_S = 90
WORKERS = 8


def plain(text: str) -> str:
    """Only letters, digits, $ and %, plus the periods inside numbers, so layout doesn't matter."""
    return re.sub(r"[^a-z0-9$%.]", "", re.sub(r"(?<!\d)\.|\.(?!\d)", "", text.lower()))


def page_text(raw: bytes) -> str:
    """The words on a web page or in a PDF."""
    if raw.startswith(b"%PDF-"):
        result = subprocess.run(["pdftotext", "-layout", "-", "-"], input=raw, capture_output=True, check=True)
        return result.stdout.decode("utf-8", "ignore")
    text = re.sub(r"(?is)<(script|style|noscript).*?</\1>", " ", raw.decode("utf-8", "ignore"))
    return html.unescape(re.sub(r"<[^>]+>", " ", text))


def fetch(url: str) -> str:
    result = subprocess.run(["curl", "-s", "-L", "-m", str(TIMEOUT_S), "-A", BROWSER, "--", url],
                            capture_output=True, check=False)
    return page_text(result.stdout)


def missing_parts(quote: str, page: str) -> list[str]:
    """The parts of a quote that are not on the page. `page` is already plain()."""
    return [part for part in quote.split(" ... ") if plain(part) not in page]


def check(topics: Mapping[str, Topic], read: Callable[[str], str] = fetch) -> int:
    """Print every fact that isn't on its page, and return how many there are."""
    facts = [(topic.id, side, fact) for topic in topics.values() for side in SIDES for fact in topic.facts[side]]
    urls = list(dict.fromkeys(fact.url for _, _, fact in facts))
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        pages = dict(zip(urls, (plain(text) for text in pool.map(read, urls)), strict=True))
    # Some sites refuse several requests at once, so read those pages again, one at a time.
    again = dict.fromkeys(fact.url for _, _, fact in facts if missing_parts(fact.quote, pages[fact.url]))
    pages = {**pages, **{url: plain(read(url)) for url in again}}
    problems = 0
    for topic_id, side, fact in facts:
        page = pages[fact.url]
        missing = missing_parts(fact.quote, page)
        if missing:
            problems += 1
            reason = f"not on the page: {' | '.join(missing)}" if page else "page could not be read"
            print(f"{topic_id}, {side}: {fact.text}\n  {reason}\n  {fact.url}")
    print(f"{len(facts)} facts on {len(urls)} pages, {problems} to look at")
    return problems


if __name__ == "__main__":
    sys.exit(1 if check(load_topics(EXPERIMENTS / "config" / "single" / "topics.yaml")) else 0)
