# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Virtual gears on the ride screen: Easier and Harder change resistance in SIM
  rides.
- `rullo app --lan`: a simple, code-protected ride screen for a tablet or phone
  on the same Wi-Fi, including old ones (iOS 9).
- An app icon for the Windows build, and a `Rullo.app` with the icon in the
  macOS download (it replaces the loose `Rullo.command`).

### Fixed

- Closing the window or terminating Rullo mid-ride no longer loses the ride. It
  is also written to disk every 10 seconds, so a force quit, crash or power cut
  loses only the last few seconds.
- A rejected setting is no longer half applied, and non-finite numbers are
  refused.
- A damaged `settings.json` is set aside as `settings.json.bad` instead of
  stopping Rullo from starting.
- Quotes in imported route and workout names can no longer add HTML attributes.
- A non-numeric ERG target or duration returns a clear error.

## [0.1.0] - 2026-10-27

First release.

### Added

- Headless core: `Telemetry`, the `Device` protocol with SIM/ERG/FREE modes,
  `SimulatedDevice`, `TelemetryBus`, deterministic `speed_from_power` physics
  and the tick loop.
- The loop sends course grade and ERG target power to the device.
- `rullo` command (also `python -m rullo`) that rides a session against the
  simulated trainer with a console HUD.
- Injectable sleep on `SimulatedDevice` so tests run faster than real time.
- CI running ruff, mypy and pytest; pre-commit hooks.
- The app (`rullo`): pair sensors, pick routes and workouts, ride with a live
  HUD, review NP/IF/TSS and laps, browse history, and change settings.
- Bluetooth FTMS trainers (read power and cadence, set grade or target power)
  and heart-rate straps via `bleak`, with automatic reconnection.
- Wahoo KICKR trainers without FTMS (for example a KICKR SNAP on firmware 2.x):
  power from Cycling Power, with grade and ERG through Wahoo's control
  characteristic. Protocol detected on connect.
- Bluetooth cadence sensors (CSC), and the last resistance command re-applied
  after a reconnect.
- ANT+ over a USB stick (via `openant`): FE-C trainers with grade, target power
  and rider weight; power meters (read only); heart-rate straps; cadence
  sensors. The pairing screen scans either radio.
- "Daylight" visual design: light paper ground, white hairline cards, one indigo
  accent, Space Grotesk numerals and Inter text (both bundled for offline use).
  The ride screen has a power ring gauge against FTP, a workout interval
  strip, a 2x2 metric grid and the route profile.
- Per-lap NP and estimated calories in the ride summary.
- Ride controls: pedal to start, pause and resume (resistance eases off), skip
  block; audio cues at the start, at block changes and in each block's last
  three seconds; the screen stays awake while riding.
- FTP ramp test that ends when you fail, jumps to the cool-down and estimates
  FTP (75% of the best minute) with one-click apply.
- Progress page: power curve (all time and last 90 days), FTP estimate (95% of
  the best 20 minutes) and training load (fitness, fatigue, form).
- Time in power and heart-rate zones; per-lap NP; `.tcx` export; `.erg` and
  `.mrc` workout import; softer descents and a cap on the steepest pitch.
- Tacx FE-C trainers over Bluetooth.
- Runs on Linux, macOS and Windows: per-platform data folders, CI on all three,
  `uv tool install`/`pipx` support, and standalone PyInstaller builds published
  for `v*` tags. libusb is bundled for ANT+ sticks.
- Delete rides from History or the ride summary (`DELETE /api/rides/<id>`);
  copies already uploaded elsewhere are not touched.
- Logo and favicon, and a consistent layout on every page and screen size.
- CONTRIBUTING, CODE_OF_CONDUCT, SECURITY, and issue and pull request templates.
- Course model with GPX import; three synthetic demo routes.
- `.zwo` workouts in ERG mode; six bundled workouts.
- Resistance controller: difficulty scaling, rate limiting, ERG ramp clamp and
  cadence-floor release.
- Session metrics (NP, IF, TSS, laps) and a dependency-free `.fit` recorder.
- Strava (OAuth) and intervals.icu uploads.
- `rullo ride` terminal rides with `--route` and `--workout`.
- Browser Ride HUD (first version, `rullo --web`, now replaced by the app): live power with zones, W/kg and %FTP, a
  course/ERG card, an elevation strip, the metric dock and a ride summary,
  streamed from the core by `rullo.bridge` over Server-Sent Events.

[Unreleased]: https://github.com/rsorrentino/rullo/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/rsorrentino/rullo/releases/tag/v0.1.0
