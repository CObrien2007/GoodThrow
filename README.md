# GoodThrow

A minimal, futuristic two-player darts counter for **301** and **501**, built with Python and Tkinter.

![GoodThrow home screen](assets/screenshot-home.png)
![GoodThrow game screen](assets/screenshot-game.png)

## Features

- **Home screen** with 301 and 501 mode cards. Click one, or press `3` / `5`.
- **Checkout routes** shown as dart chips, for example `T20 → T20 → Bull`, with the finishing double highlighted.
- **Double-out confirmation**, bust detection, and impossible-score validation.
- **Editable player names**, large tabular scores, and a highlighted active player.
- **Custom dark dialogs** for checkout confirmation and the winner screen.
- **Zero runtime dependencies**: Python's standard library only.

## Play

### Download a build

Grab the latest Windows, macOS or Linux archive from the [Releases](../../releases) page.

| OS | Download | Run |
|---|---|---|
| Windows | `GoodThrow-Windows.zip` | Unzip and run `GoodThrow.exe` |
| macOS | `GoodThrow-macOS.zip` | Unzip and open `GoodThrow.app` |
| Linux | `GoodThrow-Linux.tar.gz` | Extract and run `./GoodThrow` |

The builds are unsigned. On Windows, SmartScreen may ask you to click **More info → Run anyway**. On macOS, right-click `GoodThrow.app` and choose **Open** the first time.

### Run from source

```bash
python3 goodthrow.py
```

Requires Python 3.9 or newer with Tkinter. It ships with the installers from python.org; on Debian or Ubuntu install it with `sudo apt install python3-tk`.

## Controls

| Where | Action |
|---|---|
| Home | Click a mode card, or press `3` for 301 and `5` for 501 |
| Game | Type the visit total, then press `Enter` or click **ENTER SCORE** |
| Dialog | `Enter` confirms, `Esc` cancels |
| Header | **NEW GAME** resets the current leg, **HOME** returns to the mode picker |

## Rules

- Two players, three darts per visit, double out.
- A visit must be 0 to 180 and cannot be one of 163, 166, 169, 172, 173, 175, 176, 178 or 179.
- A finish must end on a double or the bull (50).
- Leaving 1 busts the visit: the score stays unchanged and the turn passes.
- If a checkout attempt was not finished on a double, answer "No" and the visit counts as a bust.

## Build it yourself

```bash
python3 -m pip install pyinstaller
python3 -m PyInstaller --noconfirm --clean goodthrow.spec
```

The output appears in `dist/`. PyInstaller builds for the system it runs on, so Windows, macOS and Linux builds each need to run on their own platform. The included GitHub Actions workflow does that automatically: push a tag such as `v1.0.0`, or run the workflow manually from the Actions tab.

## Project layout

```
goodthrow.py                 the application (single file, standard library only)
goodthrow.spec               PyInstaller configuration for all three platforms
assets/                      icon files and README screenshots
.github/workflows/release.yml  builds all platforms and publishes a GitHub release
itch-page.md                 copy and settings for an itch.io page
LICENSE                      MIT
```

## License

MIT. See [LICENSE](LICENSE).
