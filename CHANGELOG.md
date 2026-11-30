# Changelog

## Unreleased

## v1.2.2 – 2026-11-30 – Pages pick up updates

### Fixed

- **The today view and the system page pick up updates by themselves.** Until now only the week
  view reloaded after an update; `/heute` kept running the old script and styles until someone
  pressed the Tab button or the Pi restarted. Both pages now get the program version from their API
  (`version` in `/api/heute` and `/api/thermal`, `data-version` on the page) and reload **once**
  when it changes – at most once per change, so they never keep reloading. As long as the version
  stays the same nothing happens, and nothing looks different. Note: a page that is still running
  an older version does not know about this yet – it needs one last manual reload (Tab button) or
  a restart after updating to this version.

## v1.2.1 – 2026-11-30 – Theme decoration layer fix

### Fixed

- **`.theme-back` is visible now.** On the today view and the system page the body background was
  painted over everything behind the content, so a theme's back decoration (and the colour glow
  `--bg-glow`) never showed. With a theme active the body background is now transparent.
  Without a theme nothing changes.

## v1.2.0 – 2026-11-30 – Design themes and diagnostics log

### Added – design themes

- **Ready for themes** (a Christmas look, school colours …): a theme is a folder `themes/<name>/`
  with a `theme.css` that overrides the pages' CSS variables, optionally pictures, fonts,
  decoration layers in front of/behind the content and a `theme.js`. Guide and a template to copy:
  [themes/README.md](themes/README.md), `themes/_template/`. No theme is shipped yet.
- Choose it in `./install.sh --configure` → **Theme** (`THEME` in `config.env`): built-in, a theme,
  or **Automatic** – a theme only during the season in its `theme.json` (e.g. `12-01..12-26`).
- Preview any theme without changing settings: `/heute?theme=<name>` (also `/` and `/thermal`),
  or `app/server.py --demo --theme <name>`. Open pages reload by themselves when the theme changes.
- Own themes can live in `~/.config/raspy/themes/` – untouched by `git pull` and the watchdog.
- All colours of the today view, week view and system page are now CSS variables with the same
  names on every page (`--bg`, `--text`, `--surface`, `--cancelled` …). Without a theme every page
  looks exactly as before (checked pixel by pixel).

### Added – diagnostics log (opt-in extra in `./install.sh`, off by default)

- **Keeps a small log of problems on the Pi itself** – Wi-Fi drops, Untis/calendar/weather
  unreachable (with the reason), login rejected, under-voltage and throttling, overheating,
  SD card and file system errors, crashed services, kiosk browser gone, low disk space,
  unsynchronised clock, and power loss without shutdown (with the last sign of life).
  Only changes are written (a few KB per week), so the SD card isn't worn down.
- `raspy-diag` shows open problems, what happened in the last 7 days and at which time of day it
  usually happens, with tips; `raspy-diag check` checks everything right now; `raspy-diag export`
  saves a cleaned-up text report (to a USB stick if one is plugged in); `sudo raspy-diag clear`
  deletes the log.
- **Nothing is sent anywhere:** the service has no network access (enforced by systemd). Passwords,
  usernames, school, calendar link and coordinates are filtered out before anything is written.
  Turning the extra off deletes the log.
- Python standard library only, so it keeps working when the Python environment is broken.
  The web server now writes the state of its data sources to `/run/raspy/sources.json` (RAM).
- **On the screen, too:** the system page (hold both buttons) gets a *Diagnose* panel – open
  problems, the last 7 days with the usual time of day, a tip and the newest entries, without a
  laptop or SSH. Its data (`/api/diag`) is only served to the Pi itself, even with `LAN_ACCESS=1`.
  Without the extra the page is unchanged.

## v1.0.0 – v1.1.0 – November 2026

### Added – calendar colours in the settings

- **Event colours can be changed** in `./install.sh --configure` → *Event colours* or with
  `CALENDAR_COLORS` in `config.env` (e.g. `"geburtstag=#ff6b6b; ferien|frei=#5ac8fa; *=#d8d8e0"`).
  Existing installations keep their colours: empty means the same built-in rules as before.
  Invalid entries are skipped and logged; the rest still applies.

### Added – software watchdog (opt-in extra in `./install.sh`)

- **Installs released versions automatically, only in your time windows.** Tag a release
  (`git tag v1.2.0 && git push --tags`); the watchdog fetches it, builds and checks it in the
  background (checksums against git, compile, a test run with demo data) and switches over in the
  next window you set in `./install.sh --configure` → *Watchdog* (e.g. `Di,Do 11:35-11:50`).
  Only what changed is restarted; if the page or Untis data don't come back, it goes back to the
  previous version by itself. Never during a running system update, never by rebooting.
- **Every version in its own folder** (`releases/<version>`, link `current`). Switching is a single
  atomic step, so a power cut leaves either the old or the new version – never a mix.
- **Repairs damaged program files at boot** before the display starts (from git), undoes an
  interrupted switch, and falls back to the previous version if needed. With the boot animation it
  shows "Software Watchdog: Programmdateien werden repariert …".
- **Protects itself:** installed outside the version folders, started through a checksum check; a
  damaged copy is replaced by the previous one. It updates itself only after a new version has proven itself.
- Optional: system updates (apt) in the same windows instead of Tuesday 09:45 (`GUARD_APT=1`).
- Log with the list of changes for every update: `/var/log/raspy-guard.log`; overview: `raspy-guard status`.
- Boot animation: with the watchdog, two red eyes ("SOFTWARE WATCHDOG" … "ACTIVE") come before the logo,
  and before that the running version (e.g. `v1.2.0`) is shown for 3 seconds. After an update the
  watchdog swaps only that version image and rebuilds the initramfs of the running kernel – backed up
  first, checked afterwards, and restored automatically if it doesn't look right.

### Fixed

- The boot animation is built into the initramfs of the *running* kernel (`update-initramfs -u -k $(uname -r)`).
  Plain `-u` could pick the other kernel variant on a Pi 5, so the animation didn't show.

### Fixed

- **`./install.sh` over SSH without a terminal no longer stops halfway.** It used `sudo -v`,
  which asks for a password even when sudo otherwise works without one.
- **The boot animation no longer disappears after system updates.** Raspberry Pi OS's screen
  settings package (raindrop) resets LightDM's `display-setup-script` on every update, which
  silently removed the second half of the animation. A small repair script now puts it back after
  every package installation and before LightDM starts; your screen settings are still applied.

### Added

- `STATUS_FILE` in `config.env`: another program on the Pi (a Wi-Fi watchdog, a maintenance
  script …) can write a short notice into a file – JSON `{"message": …, "updated": <unix time>}` or
  plain text – and `/heute` shows it in the status line. Notices older than 3 minutes are ignored,
  so nothing sticks around if that program stops.
- `./install.sh --keep-boot` leaves the boot setup (boot animation, `cmdline.txt`, initramfs)
  untouched, and `--no-reboot` skips the reboot at the end. Meant for updates over SSH when
  nobody can get to the Pi if it doesn't boot.

## 2026-10-16 – Safer defaults, tests and CI

### Security

- **The secret calendar link no longer leaks.** Error messages used to contain the full iCal
  address (the HTTP library puts it into its errors), and they were shown in `/api/heute` and the
  log. Addresses are now removed from every stored or logged error.
- **The pages are only reachable on the Pi itself by default.** The kiosk doesn't need more.
  Set `LAN_ACCESS=1` in `config.env` to open them from other devices (no login – only on a network
  you trust). The server now runs on waitress instead of Flask's development server.
- **Wrong password: no more account lockouts.** After a rejected Untis login raspy only retries
  every 30 minutes, and the screen says "Untis-Login abgelehnt – Passwort prüfen".
- Only the display user can set the fan speed (instead of everyone).

### Fixed

- **The power button can't die silently any more.** If the button loop crashes, the service
  exits and systemd restarts it.
- **Fan safety net.** When the fan service stops or crashes, the fan is handed back to the
  kernel's own curve instead of staying at its last speed.
- The week view shows the coming week on Saturday and Sunday.
- Double periods are recognised from your school's period times, so schools with breaks longer
  than 20 minutes get merged cards too.

### Changed

- One Untis login session is kept between updates instead of logging in every 2 minutes.
- Automatic system updates are off by default for new installs (your earlier choice is kept).
- State files moved from `/tmp` to `/run/raspy`.
- The week view is a normal template (`templates/woche.html`, `static/woche.*`); the table code
  lives in `app/week.py`. Browsers reload automatically after an update (no manual version number).

### New

- Test suite (`python -m pytest`) and a GitHub Action that runs it together with `shellcheck`.

## 2026-10-15 – Settings menu and optional screen schedule

### New

- **Settings menu.** `./install.sh --configure` now opens a menu that shows your current settings.
  Pick only what you want to change (school, login, class, class duty, calendar, weather,
  screen schedule, buttons) instead of going through every step again. Press `t` to test the
  settings, `s` to save, `q` to quit without saving. Nothing is written until you save.
- **Screen schedule can be turned off.** The screen schedule is now a normal setting
  (`SCREEN_SCHEDULE` in `config.env`). Turn it off in the menu and the screen stays on all the time.
- **Class duty in the menu.** Rename the class duty shown on the Today page, or hide it with `-`.
- `./install.sh --configure --wizard` walks through every step, like the first setup.

### Changed

- The installer no longer asks about the screen schedule as an extra. It is part of the settings
  instead (asked during the first setup, changeable in the menu).
- Settings changes apply right away: the web server is restarted and the screen schedule is applied
  as soon as you save. If nothing changed, nothing is restarted.
- Times like `7:45` are accepted, and the end time must be after the start time.
- Pressing Ctrl+C inside a menu item only cancels that item and returns to the menu.

### Updating

```bash
git pull && ./install.sh
```

If you had turned the screen schedule off in an earlier version, it stays off
(`SCREEN_SCHEDULE=0` is added to your `config.env` automatically). Note: "off" now means the
screen is always on. Before, it still went dark after 10 minutes without input.
