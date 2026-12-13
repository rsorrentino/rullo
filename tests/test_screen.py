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

"""The Wi-Fi ride screen: a code-protected second listener for old tablets."""

import asyncio
import re
from collections.abc import AsyncIterator
from pathlib import Path

import pytest

from rullo.app import App, serve_app
from rullo.config import Settings
from rullo.library import Library


@pytest.fixture
async def screen(tmp_path: Path) -> AsyncIterator[tuple[App, int]]:
    app = App(Library(tmp_path), Settings(), tmp_path / "s.json")
    ready: asyncio.Future[str] = asyncio.get_running_loop().create_future()
    task = asyncio.ensure_future(
        serve_app(app, port=0, lan_port=0, on_lan_ready=ready.set_result)
    )
    url = await ready
    yield app, int(url.split(":")[2].split("/")[0])
    task.cancel()
    await asyncio.gather(task, return_exceptions=True)


async def _status(port: int, method: str, path: str, extra: str = "") -> bytes:
    reader, writer = await asyncio.open_connection("127.0.0.1", port)
    head = f"{method} {path} HTTP/1.1\r\nHost: 192.168.1.5:{port}\r\n{extra}\r\n"
    writer.write(head.encode())
    line = await asyncio.wait_for(reader.readline(), 5)
    writer.close()
    return line.split()[1]


async def test_the_code_opens_the_screen_only(screen: tuple[App, int]) -> None:
    app, port = screen
    code = app.screen_code
    assert re.fullmatch(r"\d{6}", code)
    assert await _status(port, "GET", f"/?code={code}") == b"200"
    assert await _status(port, "GET", f"/events?code={code}") == b"200"
    for path in ("/api/settings", "/api/rides", "/api/library"):
        assert await _status(port, "GET", f"{path}?code={code}") == b"404"
    pause = f"/api/ride/pause?code={code}"
    assert await _status(port, "POST", pause) == b"403"  # no X-Rullo
    assert await _status(port, "POST", pause, "X-Rullo: 1\r\n") == b"409"


async def test_wrong_codes_lock_the_screen(screen: tuple[App, int]) -> None:
    app, port = screen
    assert await _status(port, "GET", "/events") == b"403"
    for _ in range(20):
        await _status(port, "GET", "/events?code=nope")
    assert await _status(port, "GET", f"/events?code={app.screen_code}") == b"403"


def test_the_screen_page_is_plain_es5() -> None:
    page = Path(__file__).parent.parent / "src/rullo/web/screen.html"
    script = page.read_text(encoding="utf-8").split("<script>")[1]
    assert not re.search(
        r"=>|`|\b(let|const|async|await|class)\b|\?\?|\?\.|fetch\(", script
    )
