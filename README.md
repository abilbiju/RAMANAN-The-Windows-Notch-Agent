# Ramanan – Your Windows Notch Agent

A Dynamic Island–style notch for Windows 10/11, inspired by NotchNook, written in Python + PySide6.
Its pixel-art mascot is a fan tribute to Ramanan from *Punjabi House*, and since v2.0 you can swap him for one of
eleven other characters, plus a special-edition Doctor Doom (v2.1). Every mascot is an unofficial fan tribute; the
project isn't affiliated with any of the films, studios or actors (see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md#mascots)).

![Ramanan preview](docs/preview.png)

![The mascot cast doing their signature moves](docs/cast.gif)

## Download

Grab `Ramanan.exe` from the [Releases](../../releases) page and double-click it. That's all: no install and no Python
needed. It runs on Windows 10 (1809+) and Windows 11, 64-bit.

The exe isn't code-signed, so the first time Windows may show **"Windows protected your PC"**. Click
**More info → Run anyway**.

## Use the app

The app has no console window and keeps running in the background. Its icon sits in the taskbar's notification
area (click the `^` arrow if Windows has tucked it away; drag it onto the taskbar to keep it visible).

- **Hover** the notch at the top of the screen to expand it. **Right-click** it for a quick menu.
- **Drag** it to any screen edge to dock it there, or drop it mid-screen to float it as a pill.
- **Ctrl+Alt+N** opens and closes the notch from anywhere (turn it off in Settings → Behaviour).
- **Tray icon:** click to open the notch, double-click for Settings, right-click for Show/Hide, a quick 25-minute
  focus, Settings, Restart and Quit.
- **Start with Windows:** Settings → Behaviour. Move `Ramanan.exe` to its permanent folder *before* enabling
  this, because the startup entry remembers the exe's current path.

## Customisation (Settings window)

| Tab | Options |
|---|---|
| Appearance | Resting style (pill / slim bar / invisible), resting width, overall size (85–130 %), display (a fixed screen, follow the mouse or follow the active window), surface (black / glass / ocean / neon), accent colour (album artwork or custom), visualizer on/off, mascot (pick one of 13 characters, or none) |
| Behaviour | Start with Windows, position lock, hide in fullscreen apps, hover delay, HUD duration, default tab, show Mirror tab, Ctrl+Alt+N hotkey, timer chime, now-playing pill, track-change announcements, synced lyrics |
| Notifications | Turn each HUD on/off: volume, brightness, Caps/Num Lock, Do Not Disturb, battery, camera/mic, downloads, timers, network, Bluetooth, screenshots |

Most changes apply instantly. Only *Size* needs a restart, and there's a button for it.
Settings are stored in `HKCU\Software\WinNotch`, and the shelf and log in `~\.winnotch` (the project's original name).

## Build the exe

```powershell
powershell -ExecutionPolicy Bypass -File build.ps1    # -> dist\Ramanan.exe
python tools\make_screenshots.py                      # -> docs\preview.png
```

## Run from source

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python main.py            # --demo replays every HUD, --settings opens Settings
```

## Features

| Area | What it shows | How it works |
|---|---|---|
| Now playing | Compact art + visualizer pill; expanded player with seek bar, ±15 s, prev/next | Windows global media sessions (WinRT) |
| Media extras | Synced lyrics, album-art accent colour, output-device switcher | LRCLIB API, Core Audio peak meter, `IPolicyConfig` |
| File shelf | Drop files on the notch, drag them out later | Paths stored in `~/.winnotch/shelf.json` |
| Mirror | Webcam preview; camera only on while the tab is open | QtMultimedia |
| Timer | Countdown with presets, stopwatch and Pomodoro (25 / 5, long break after 4 rounds). Runs as a live pill; when time's up you get a HUD, a chime and a party from the mascot | `notch/ui/timer.py` |
| Network | "Wi-Fi connected (name)", "Offline", "Back online" HUDs | WinRT `NetworkInformation` |
| Bluetooth | Device connected / disconnected HUDs | WinRT `DeviceInformation` + `BluetoothDevice` selectors |
| Screenshots | "Screenshot saved" HUD with a thumbnail and Show in folder | Watches the Screenshots known folder |
| Hotkey | Ctrl+Alt+N opens / closes the notch, staying open until the cursor arrives | `RegisterHotKey` |
| Multi-monitor | Pin to a screen, or follow the mouse or the active window | `MonitorFromWindow` |
| Volume / brightness | HUD with level bar | Core Audio, `WmiMonitorBrightnessEvent` |
| Caps Lock / Num Lock | On/Off HUD | `GetKeyState` |
| Do Not Disturb | On/Off HUD | Focus Assist WNF state |
| Battery | Charging animation, unplug, full, low-battery warnings | psutil |
| Camera / mic | Green / orange dots + "in use by <app>" HUD | CapabilityAccessManager consent store |
| Downloads | Live activity with size + speed, "Download complete → Show" | Watches Downloads for `.crdownload` / `.part` |
| Fullscreen | Hides in games, videos, presentations | `SHQueryUserNotificationState` |
| Mascot | Pixel-art Ramanan who blinks, dances with real moves (bhangra, disco, wave, flex…) when music plays, and has moods: sleepy when idle, sweating on low battery, partying when a download or charge finishes, shocked when the camera turns on | Drawn in code (`notch/ui/mascot.py`) |
| Mascot cast | Swap Ramanan for Kuthiravattom Pappu, Manavalan, Manoharan, Aadu Thoma, Mr. Bean, Jack Sparrow, Spider-Man, Iron Man, Batman, The Joker, Deadpool or the special-edition Doctor Doom. Each has the same moods and dances plus a signature move (spanner sparks, shades glint, steering wheel, mundu swing, Teddy hug, compass, web, repulsors, cape, "HA HA", finger guns, Doom's green sorcery) and their own backdrop (road roller, car, lorry, Mini, Black Pearl, bats…) | `notch/ui/cast.py`; preview with `python tools\make_cast_gif.py` |

## License

MIT. See [LICENSE](LICENSE). Bundled libraries keep their own licenses: see
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
