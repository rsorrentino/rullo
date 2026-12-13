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

"""Settings and on-disk locations, following each platform's conventions."""

import json
import logging
import math
import os
import sys
from dataclasses import asdict, dataclass, fields, replace
from pathlib import Path
from typing import Any, ClassVar

logger = logging.getLogger(__name__)


def _platform_dir(kind: str) -> Path:
    """Where settings ("config") or rides and imports ("data") live.

    XDG variables win everywhere (handy for tests and portable setups);
    otherwise Linux uses XDG defaults, macOS Application Support and Windows
    %APPDATA% (settings, which roam) and %LOCALAPPDATA% (rides).
    """
    xdg = os.environ.get("XDG_CONFIG_HOME" if kind == "config" else "XDG_DATA_HOME")
    if xdg:
        return Path(xdg) / "rullo"
    home = Path.home()
    if sys.platform == "win32":
        var = "APPDATA" if kind == "config" else "LOCALAPPDATA"
        return Path(os.environ.get(var) or home / "AppData" / "Roaming") / "Rullo"
    if sys.platform == "darwin":
        return home / "Library" / "Application Support" / "Rullo"
    default = home / ".config" if kind == "config" else home / ".local" / "share"
    return default / "rullo"


def config_dir() -> Path:
    return _platform_dir("config")


def data_dir() -> Path:
    return _platform_dir("data")


@dataclass
class Settings:
    """Rider, trainer and account settings, persisted as JSON."""

    mass_kg: float = 78.0
    ftp: int = 250
    difficulty: float = 0.5  # fraction of real grade the trainer applies
    cadence_floor: int = 55
    descent_scale: float = 0.5  # descents feel this fraction of the scaled grade
    grade_cap: float = 15.0  # % the trainer never exceeds
    max_hr: int = 0  # bpm; 0 = unknown (no heart-rate zones)
    sim_power: int = 200  # what the simulated rider holds in SIM mode
    strava_client_id: str = ""
    strava_client_secret: str = ""
    strava_access_token: str = ""
    strava_refresh_token: str = ""
    strava_expires_at: int = 0
    strava_athlete: str = ""
    intervals_athlete_id: str = "0"  # 0 = the athlete who owns the API key
    intervals_api_key: str = ""

    SECRET: ClassVar[frozenset[str]] = frozenset(
        {
            "strava_client_secret",
            "strava_access_token",
            "strava_refresh_token",
            "intervals_api_key",
        }
    )
    EDITABLE: ClassVar[frozenset[str]] = frozenset(
        {
            "mass_kg",
            "ftp",
            "difficulty",
            "cadence_floor",
            "descent_scale",
            "grade_cap",
            "max_hr",
            "sim_power",
            "strava_client_id",
            "strava_client_secret",
            "intervals_athlete_id",
            "intervals_api_key",
        }
    )

    @classmethod
    def load(cls, path: Path) -> "Settings":
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(raw, dict):
                raise ValueError("not a JSON object")
        except FileNotFoundError:
            return cls()
        except ValueError as exc:  # damaged: keep a copy, it may hold tokens
            backup = path.with_name(path.name + ".bad")
            path.replace(backup)
            logger.warning(
                "could not read %s (%s); using defaults, old file kept as %s",
                path,
                exc,
                backup.name,
            )
            return cls()
        known = {f.name for f in fields(cls)}
        return cls(**{k: v for k, v in raw.items() if k in known})

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(asdict(self), f, indent=2)
        tmp.replace(path)

    def update(self, changes: dict[str, Any]) -> None:
        """Apply edits from the UI, coercing to each field's type.

        All or nothing: a rejected value raises ValueError and changes nothing.
        """
        draft = replace(self)
        types = {f.name: f.type for f in fields(self)}
        for key, value in changes.items():
            if key not in self.EDITABLE:
                raise ValueError(f"{key} is not editable")
            if key in self.SECRET and value == "":
                continue  # blank means "keep the stored secret"
            kind = types[key]
            coerced: float | int | str
            if kind in (float, "float"):
                coerced = float(value)
                if not math.isfinite(coerced):
                    raise ValueError(f"{key} must be a number")
            elif kind in (int, "int"):
                try:
                    coerced = int(value)
                except OverflowError as exc:
                    raise ValueError(f"{key} must be a number") from exc
            else:
                coerced = str(value).strip()
            setattr(draft, key, coerced)
        if draft.ftp <= 0 or draft.mass_kg <= 0:
            raise ValueError("FTP and mass must be positive")
        draft.difficulty = min(max(draft.difficulty, 0.0), 1.0)
        draft.descent_scale = min(max(draft.descent_scale, 0.0), 1.0)
        draft.grade_cap = min(max(draft.grade_cap, 1.0), 25.0)
        draft.max_hr = max(draft.max_hr, 0)
        vars(self).update(vars(draft))

    def public(self) -> dict[str, Any]:
        """Settings for the UI: secrets are reported as set/unset only."""
        out = {k: v for k, v in asdict(self).items() if k not in self.SECRET}
        out |= {f"{k}_set": bool(getattr(self, k)) for k in self.SECRET}
        out["strava_connected"] = bool(self.strava_refresh_token)
        return out
