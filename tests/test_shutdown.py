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

"""Closing the app mid-ride: the real process, stopped by a signal."""

import json
import os
import signal
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import pytest


@pytest.mark.skipif(sys.platform == "win32", reason="POSIX signals")
@pytest.mark.parametrize("name", ["SIGTERM", "SIGHUP"])
def test_a_signal_stops_and_saves_the_ride(tmp_path: Path, name: str) -> None:
    env = os.environ | {
        "XDG_CONFIG_HOME": str(tmp_path),
        "XDG_DATA_HOME": str(tmp_path),
        "PYTHONUNBUFFERED": "1",
    }
    command = [sys.executable, "-m", "rullo", "app", "--no-browser", "--port", "0"]
    with subprocess.Popen(
        command, env=env, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True
    ) as process:
        try:
            assert process.stdout is not None
            url = process.stdout.readline().split()[4]  # "Rullo is running at URL"
            start = urllib.request.Request(
                url + "api/ride/start", json.dumps({}).encode(), {"X-Rullo": "1"}
            )
            urllib.request.urlopen(start, timeout=10).close()
            time.sleep(1.5)  # well short of the first periodic checkpoint
            process.send_signal(getattr(signal, name))
            assert process.wait(15) == 0
        finally:
            process.kill()
    rides = tmp_path / "rullo" / "rides"
    assert sorted(p.suffix for p in rides.iterdir()) == [".fit", ".json"]
    assert json.loads(next(rides.glob("*.json")).read_text())["error"] is None
