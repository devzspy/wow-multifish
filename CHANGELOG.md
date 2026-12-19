# Changelog

All notable changes to WoW MultiFish are documented here. Version
numbers match GitHub release tags (e.g. version `1.0.0` is tagged
`v1.0.0`).

This file is also bundled into the app itself - see "What's new" in the
main window.

## [1.3.0] - 2026-12-19

### Added
- Live lure timer countdown in the main window, for anyone who keeps it
  open on the side instead of relying on the expiry beep alone.

## [1.2.1] - 2026-12-19

### Fixed
- The "Recast" reminder never actually spoke: PowerShell was silently
  failing to parse the phrase as an argument (fixed by passing it into a
  script block instead), and the failure was swallowed without logging
  it. It now speaks correctly, and a future failure would show up in the
  log instead of going unnoticed.

## [1.2.0] - 2026-12-19

### Added
- Spoken "Recast" reminder: if 32 seconds pass without hearing your
  fishing keyword again, the app says "Recast" out loud (via Windows'
  built-in text-to-speech) so you notice a cast that quietly expired
  without a bite. It keeps nudging every 32 seconds until you say your
  keyword again.

## [1.1.0] - 2026-12-18

### Added
- Lure buff timer: say "lure five" or "lure ten" when you apply a 5- or
  10-minute fishing lure, and the app alerts you with a distinct
  low-pitched tone when it's about to run out - no more losing track of
  it mid-session.

## [1.0.0] - 2026-12-09

First tagged release. Everything up to this point had shipped under a
single rolling "latest" build; from here on each release gets its own
version and changelog entry.

### Added
- In-app update check: on startup the app checks GitHub for a newer
  release and asks whether to open the download page - it never
  downloads or installs anything on its own, so you always decide.
- "What's new" button in the main window, showing this changelog
  without having to visit GitHub.
- Confirmation beep when the keyword is recognized, so you can tell
  "heard but missed the fish" apart from "never heard at all."
- Single-instance guard: launching a second copy now shows a notice
  instead of silently running two copies side by side.
- Persistent status window alongside the tray icon.
- GitHub Actions workflow that builds and publishes a release
  automatically.

### Changed
- Releases are now tagged per version (e.g. `v1.0.0`) instead of a
  single rolling `latest` build, so the in-app update checker has a
  real version to compare against.
