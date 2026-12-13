# Rullo - offline indoor-cycling training app.
# Copyright (C) 2026 The Rullo contributors
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.

"""Release staging: the macOS download is an app bundle with the Rullo icon."""

import importlib.util
import plistlib
import sys
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.skipif(sys.platform == "win32", reason="needs POSIX file modes")
def test_the_macos_archive_holds_an_app_with_an_icon(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    spec = importlib.util.spec_from_file_location("stage", ROOT / "packaging/stage.py")
    assert spec and spec.loader
    stage = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(stage)
    built = tmp_path / "rullo" / "rullo"  # stands in for the PyInstaller output
    built.parent.mkdir()
    built.write_text("#!/bin/sh\n")
    built.chmod(0o755)
    monkeypatch.setattr(stage, "DIST", tmp_path)
    monkeypatch.setattr(sys, "platform", "darwin")

    with zipfile.ZipFile(stage.main("mac")) as archive:
        app = "mac/Rullo.app/Contents/"
        info = plistlib.loads(archive.read(app + "Info.plist"))
        icon = archive.read(app + "Resources/" + info["CFBundleIconFile"])
        assert icon.startswith(b"icns")
        for program in (
            "MacOS/" + info["CFBundleExecutable"],
            "Resources/Rullo.command",
            "Resources/rullo/rullo",  # what Rullo.command runs
        ):
            assert archive.getinfo(app + program).external_attr >> 16 & 0o111, program
