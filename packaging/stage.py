# Rullo - offline indoor-cycling training app.
# SPDX-License-Identifier: GPL-3.0-or-later
"""Stage and archive a PyInstaller build for release: `python packaging/stage.py NAME`.

Copies the platform's extras (Linux installer and desktop entry) next to the
built app, or wraps it in Rullo.app on macOS, and writes dist/NAME.tar.gz on
Linux or dist/NAME.zip elsewhere.
"""

import plistlib
import shutil
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"


def macos_app(stage: Path) -> None:
    """Rullo.app, for its icon: it opens Rullo in a Terminal window."""
    contents = stage / "Rullo.app" / "Contents"
    resources = contents / "Resources"
    shutil.copytree(DIST / "rullo", resources / "rullo")
    shutil.copy(ROOT / "packaging" / "icons" / "rullo.icns", resources)
    command = resources / "Rullo.command"
    shutil.copy(ROOT / "packaging" / "macos" / "Rullo.command", command)
    command.chmod(0o755)
    launcher = contents / "MacOS" / "Rullo"
    launcher.parent.mkdir()
    launcher.write_text(
        "#!/bin/sh\n"
        'exec open -a Terminal "$(dirname "$0")/../Resources/Rullo.command"\n',
        encoding="utf-8",
    )
    launcher.chmod(0o755)
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    info = {
        "CFBundleName": "Rullo",
        "CFBundleIdentifier": "io.github.rsorrentino.rullo",
        "CFBundlePackageType": "APPL",
        "CFBundleExecutable": launcher.name,
        "CFBundleIconFile": "rullo.icns",
        "CFBundleShortVersionString": project["project"]["version"],
        "LSUIElement": True,  # the Terminal window is the app's visible face
    }
    (contents / "Info.plist").write_bytes(plistlib.dumps(info))


def main(name: str) -> Path:
    stage = DIST / name
    if stage.exists():
        shutil.rmtree(stage)
    stage.mkdir(parents=True)
    if sys.platform == "darwin":
        macos_app(stage)
    else:
        shutil.copytree(DIST / "rullo", stage / "rullo")
    shutil.copy(ROOT / "LICENSE", stage / "LICENSE")
    if sys.platform.startswith("linux"):
        for extra in ("install.sh", "rullo.desktop"):
            shutil.copy(ROOT / "packaging" / "linux" / extra, stage / extra)
        shutil.copy(ROOT / "src" / "rullo" / "web" / "logo.svg", stage / "logo.svg")
        archive = shutil.make_archive(str(DIST / name), "gztar", DIST, name)
    else:
        archive = shutil.make_archive(str(DIST / name), "zip", DIST, name)
    print(archive)
    return Path(archive)


if __name__ == "__main__":
    main(sys.argv[1])
