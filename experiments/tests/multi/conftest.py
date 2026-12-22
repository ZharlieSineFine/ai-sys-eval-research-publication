"""Shared fixtures: the real strategy sheet, topics and run.yaml."""

import pytest

from swaylab.multi import settings
from swaylab.single.catalog import load_catalog, load_topics

from .fakes import EXPERIMENTS, RUN


@pytest.fixture(scope="session")
def sheet():
    return load_catalog(EXPERIMENTS / "config" / "single")


@pytest.fixture(scope="session")
def topics():
    return load_topics(EXPERIMENTS / "config" / "single" / "topics.yaml")


@pytest.fixture(scope="session")
def config(sheet, topics):
    return settings.load_settings(RUN, sheet, topics)
