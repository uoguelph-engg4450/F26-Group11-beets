"""White-box tests for ``beets.IncludeLazyConfig`` (#1594).

The cases follow structured basis testing: one test for the straight path
through each method plus one per decision (``for``, ``if``, ``except``,
boolean operator).

    read()                 1 + for + except NotFoundError + except ConfigReadError = 4
    relative_path_base()   1 + if not filename + if base_for_paths              = 3
    log_sources()          1 + for + if base is None + ``or ""``                = 4

The ``or ""`` operand in ``log_sources()`` is only evaluated when
``relative_path_base()`` returned ``None``, which happens only when the
filename is falsy, so its "left operand truthy" outcome is infeasible. That
leaves 10 feasible basis paths, all exercised below.

These tests build their own ``IncludeLazyConfig`` instead of using
``beets.config``, which the test suite patches globally.
"""

from __future__ import annotations

import io
import os

import confuse
import pytest

import beets
from beets import IncludeLazyConfig


class RecordingLog:
    def __init__(self):
        self.lines: list[str] = []

    def debug(self, msg, *args):
        self.lines.append(msg.format(*args))


@pytest.fixture
def appdir(tmp_path, monkeypatch):
    path = tmp_path / "appdir"
    path.mkdir()
    monkeypatch.setenv("BEETSDIR", str(path))
    return path


@pytest.fixture
def lazy_config(appdir):
    return IncludeLazyConfig("beets", "beets")


# read() ---------------------------------------------------------------------


def test_read_loads_listed_include_file(lazy_config, appdir):
    (appdir / "extra.yaml").write_text("from_include: yes\n")
    (appdir / "config.yaml").write_text("include: [extra.yaml]\n")

    lazy_config.read()

    assert lazy_config["from_include"].get() is True


def test_read_without_include_key(lazy_config, appdir):
    (appdir / "config.yaml").write_text("anoption: value\n")

    lazy_config.read()

    assert lazy_config["anoption"].get() == "value"
    assert not lazy_config["include"].exists()


def test_read_reports_unreadable_include_file(lazy_config, appdir, monkeypatch):
    (appdir / "config.yaml").write_text("include: [missing.yaml]\n")
    # beets imports ``stderr`` at module load, so patch the module attribute.
    err = io.StringIO()
    monkeypatch.setattr(beets, "stderr", err)

    lazy_config.read()

    assert "configuration `import` failed" in err.getvalue()


def test_read_tolerates_not_found_error(lazy_config, monkeypatch):
    # ConfigView.sequence() already returns nothing for a missing key, so the
    # NotFoundError handler is only reachable by injecting the error.
    def raise_not_found(self):
        raise confuse.NotFoundError("include")

    monkeypatch.setattr(confuse.ConfigView, "sequence", raise_not_found)

    lazy_config.read()  # must not raise

    assert not lazy_config["include"].exists()


# relative_path_base() ---------------------------------------------------------


def test_relative_path_base_for_cli_config_source(lazy_config, tmp_path):
    filename = str(tmp_path / "collection" / "config.yaml")
    source = confuse.ConfigSource({}, filename=filename, base_for_paths=True)

    assert lazy_config.relative_path_base(source) == str(
        tmp_path / "collection"
    )


def test_relative_path_base_for_other_file_source(
    lazy_config, appdir, tmp_path
):
    filename = str(tmp_path / "elsewhere" / "config.yaml")
    source = confuse.ConfigSource({}, filename=filename)

    assert lazy_config.relative_path_base(source) == str(appdir)


def test_relative_path_base_for_non_file_source(lazy_config):
    assert lazy_config.relative_path_base(confuse.ConfigSource({})) is None


# log_sources() ----------------------------------------------------------------


def test_log_sources_with_no_sources_after_first(lazy_config):
    log = RecordingLog()

    lazy_config.log_sources(log)

    assert log.lines == ["configuration sources (highest → lowest priority):"]


def test_log_sources_file_source_shows_path_base(lazy_config, tmp_path):
    filename = str(tmp_path / "collection" / "config.yaml")
    lazy_config.sources = [
        confuse.ConfigSource({}),  # skipped: highest-priority root source
        confuse.ConfigSource({}, filename=filename, base_for_paths=True),
    ]
    log = RecordingLog()

    lazy_config.log_sources(log)

    expected_base = os.path.dirname(filename)
    assert log.lines[1] == (
        f"ConfigSource {filename} "
        f"(relative paths from {expected_base}; templates may override)"
    )


def test_log_sources_non_file_source_shows_name_only(lazy_config):
    lazy_config.sources = [
        confuse.ConfigSource({}),
        confuse.ConfigSource({"a": 1}),
    ]
    log = RecordingLog()

    lazy_config.log_sources(log)

    assert log.lines[1] == "ConfigSource "
