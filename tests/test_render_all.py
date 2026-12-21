"""tools/render_all.sh must run under any POSIX sh (macOS ships bash 3.2, whose
/bin/sh rejects process substitution and has no mapfile; BSD grep has no -P).
Runs the script on a copy of the repo with a stub OpenSCAD, so out/ is untouched."""
import re
import shutil
import stat
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SHELLS = [s for s in ("sh", "bash") if shutil.which(s)]


def catalogue_parts():
    line = re.search(r"^PARTS\s*=\s*\[([^\]]+)\]", (ROOT / "catalogue.scad").read_text(), re.M)
    return re.findall(r'"([^"]+)"', line.group(1))


@pytest.fixture
def sandbox(tmp_path):
    (tmp_path / "tools").mkdir()
    shutil.copy(ROOT / "tools" / "render_all.sh", tmp_path / "tools")
    shutil.copy(ROOT / "catalogue.scad", tmp_path)
    stub = tmp_path / "fake_openscad"
    stub.write_text('#!/bin/sh\necho "$@" >> "$(dirname "$0")/calls.txt"\n')
    stub.chmod(stub.stat().st_mode | stat.S_IEXEC)
    return tmp_path


def run(sandbox, shell, *args, openscad=None):
    return subprocess.run(
        [shell, str(sandbox / "tools" / "render_all.sh"), *args],
        env={"PATH": "/usr/bin:/bin", "OPENSCAD": openscad or str(sandbox / "fake_openscad")},
        capture_output=True, text=True,
    )


def rendered(sandbox):
    calls = (sandbox / "calls.txt").read_text().splitlines()
    return [re.search(r'part="([^"]+)"', c).group(1) for c in calls]


@pytest.mark.parametrize("shell", SHELLS)
def test_renders_every_catalogue_part(sandbox, shell):
    result = run(sandbox, shell)
    assert result.returncode == 0, result.stderr
    assert rendered(sandbox) == catalogue_parts()


@pytest.mark.parametrize("shell", SHELLS)
def test_renders_only_named_parts(sandbox, shell):
    result = run(sandbox, shell, "clip", "tile_full")
    assert result.returncode == 0, result.stderr
    assert rendered(sandbox) == ["clip", "tile_full"]


@pytest.mark.parametrize("shell", SHELLS)
def test_failed_render_stops_and_shows_log(sandbox, shell):
    bad = sandbox / "bad_openscad"
    bad.write_text('#!/bin/sh\necho "ERROR: boom" >&2\nexit 1\n')
    bad.chmod(bad.stat().st_mode | stat.S_IEXEC)
    result = run(sandbox, shell, "clip", "tile_full", openscad=str(bad))
    assert result.returncode != 0
    assert "ERROR: boom" in result.stderr
    assert not (sandbox / "out" / "tile_full.log").exists()


def test_no_bash_only_constructs():
    text = (ROOT / "tools" / "render_all.sh").read_text()
    for banned in ("mapfile", "readarray", "<(", "grep -P", "grep -oP", "pipefail"):
        assert banned not in text, banned
