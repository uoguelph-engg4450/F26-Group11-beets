"""Acceptance test for #1594: a configuration passed with ``-c`` can live next
to its library and music, and the whole folder can be moved.

The test runs the real ``beet`` command in a subprocess so that the library is
opened exactly as it is for a user, without any test-harness shortcuts.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from beets.test import _common


def _isolated_env(tmp_path: Path) -> dict[str, str]:
    """Environment that keeps beets away from the developer's own config."""
    env = dict(os.environ)
    home = tmp_path / "home"
    appdir = tmp_path / "appdir"
    home.mkdir()
    appdir.mkdir()
    env.update(
        BEETSDIR=str(appdir),
        HOME=str(home),
        USERPROFILE=str(home),
        APPDATA=str(home / "AppData" / "Roaming"),
    )
    return env


def _beet(*args: str, cwd: Path, env: dict[str, str]) -> str:
    """Run ``beet`` and return its combined output; fail on a non-zero exit."""
    result = subprocess.run(
        [sys.executable, "-m", "beets", *args],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=120,
    )
    output = result.stdout + result.stderr
    assert result.returncode == 0, output
    return output


@pytest.fixture
def setup(tmp_path):
    env = _isolated_env(tmp_path)
    collection = tmp_path / "collection"
    collection.mkdir()
    (collection / "config.yaml").write_text(
        "library: library.db\n"
        "directory: Music\n"
        "import:\n"
        "  copy: yes\n"
        "  write: no\n"
    )
    incoming = tmp_path / "incoming"
    incoming.mkdir()
    shutil.copy(_common.RSRC / "full.mp3", incoming / "track.mp3")
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    return tmp_path, env, collection, incoming, elsewhere


def test_collection_with_cli_config_can_be_moved(setup):
    tmp_path, env, collection, incoming, elsewhere = setup
    appdir = Path(env["BEETSDIR"])

    # 1. Import a track using the collection's config, from an unrelated cwd.
    _beet(
        "-c",
        str(collection / "config.yaml"),
        "import",
        "-A",
        "-q",
        str(incoming),
        cwd=elsewhere,
        env=env,
    )

    # Library and music are created beside the config, not in BEETSDIR or cwd.
    assert (collection / "library.db").is_file()
    imported = list((collection / "Music").rglob("*.mp3"))
    assert len(imported) == 1
    assert not (appdir / "library.db").exists()
    assert not (appdir / "Music").exists()
    assert not (elsewhere / "Music").exists()

    # 2. Move the whole collection folder somewhere else.
    moved = tmp_path / "moved" / "collection"
    moved.parent.mkdir()
    shutil.move(str(collection), str(moved))

    # 3. The moved config still finds its library and music, from another cwd.
    other_cwd = tmp_path / "other_cwd"
    other_cwd.mkdir()
    moved_config = str(moved / "config.yaml")
    titles = _beet(
        "-c", moved_config, "ls", "-f", "$title", cwd=other_cwd, env=env
    )
    assert titles.strip() == "full"

    listed = _beet("-c", moved_config, "ls", "-p", cwd=other_cwd, env=env)
    listed_path = Path(listed.strip())
    assert listed_path.is_file()
    assert listed_path.resolve().is_relative_to((moved / "Music").resolve())

    # Path resolution never moves or copies files on its own.
    assert not (appdir / "library.db").exists()
    assert list((moved / "Music").rglob("*.mp3")) == [
        moved / imported[0].relative_to(collection)
    ]


def test_verbose_output_shows_cli_config_path_base(setup):
    _, env, collection, _, elsewhere = setup
    config_path = collection / "config.yaml"

    output = _beet(
        "-v", "-c", str(config_path), "version", cwd=elsewhere, env=env
    )

    cli_line = next(
        line for line in output.splitlines() if str(config_path) in line
    )
    assert f"relative paths from {collection}" in cli_line
    assert "templates may override" in cli_line
