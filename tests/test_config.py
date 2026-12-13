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

"""Settings tests: rejected edits and unreadable files."""

from pathlib import Path

import pytest

from rullo.config import Settings


@pytest.mark.parametrize(
    "changes",
    [
        {"ftp": -5},
        {"ftp": "abc"},
        {"ftp": float("inf")},
        {"mass_kg": "nan"},
        {"difficulty": "nan"},
        {"mass_kg": 70, "ftp": 0},
    ],
)
def test_a_rejected_edit_changes_nothing(changes: dict[str, object]) -> None:
    settings = Settings()
    with pytest.raises(ValueError):
        settings.update(changes)
    assert settings == Settings()


@pytest.mark.parametrize("content", [b"{", b"[1]", b"\xff\xfe"])
def test_an_unreadable_file_is_set_aside(tmp_path: Path, content: bytes) -> None:
    path = tmp_path / "settings.json"
    path.write_bytes(content)
    assert Settings.load(path) == Settings()
    assert (tmp_path / "settings.json.bad").read_bytes() == content  # tokens kept
