# WebcamVR

Turn a regular PC game into a more immersive, camera-controlled experience using a webcam and a normal monitor.

WebcamVR has two complementary modes:

- **Screen Window mode:** head-tracked perspective on a normal display, creating a 3D-window effect in a game or 3D scene that exposes a suitable camera/rendering interface.
- **Motion Control mode:** head, hand and body tracking drive a configurable virtual controller and game-specific input profiles.
- **OpenXR tracking bridge:** publishes camera landmarks and virtual-controller state to a local OpenXR runtime.

> **Current status: v0.2 bridge milestone.** The camera preview, MediaPipe Holistic tracking and visual virtual controller work. An opt-in versioned UDP stream now publishes tracking packets on localhost. A complete OpenXR runtime and game connection are not implemented yet.

## Features

- Camera selection with `--camera`.
- Face, pose and both-hand landmark visualization.
- Virtual left/right sticks, pinch triggers and fist/grip indicators.
- FPS and tracking status overlay.
- Optional local UDP tracking stream with sequence numbers and protocol version.
- Safe by default: no stream socket or game inputs are enabled unless requested.

## Fedora / Linux setup

Use a virtual environment. MediaPipe's wheel availability depends on your Python version; Python 3.10–3.12 is the safest starting point for this prototype.

```bash
git clone https://github.com/kingmackpro/cam-screen-vr.git
cd cam-screen-vr

python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[tracking,dev]'
```

If the MediaPipe install fails on your system Python, create the environment with a supported Python version (for example, `python3.12 -m venv .venv`) and repeat the install.

On Fedora Kinoite, install host camera permissions / device support through the system's supported package workflow. Make sure your user can access the camera device.

## Run

Camera preview only:

```bash
webcamvr
```

Choose another camera index if needed:

```bash
webcamvr --camera 1
```

Publish tracking packets to the local bridge (UDP loopback, port 4242):

```bash
webcamvr --stream
```

Choose a different local destination:

```bash
webcamvr --stream --stream-host 127.0.0.1 --stream-port 4242
```

The stream is opt-in and defaults to `127.0.0.1`; packets are not sent to the internet. The packet schema, coordinate conventions and receiver requirements are documented in [TRACKING_STREAM_V1.md](docs/TRACKING_STREAM_V1.md).

Press **Q** or **Esc** in the preview window to quit.

## Tests

```bash
pytest
```

## Next targets

1. Add head-orientation estimation and calibration to the tracking model.
2. Build a minimal virtual OpenXR runtime that consumes the local tracking stream.
3. Validate headset pose and runtime discovery with an OpenXR test application.
4. Connect the runtime to Cordial's experimental Roblox Quest/OpenXR path.
5. Add controller poses/actions and robust tracking-loss handling.
6. Improve monitor presentation and head-tracked Screen Window mode.

"Any game" is a long-term compatibility goal, not a current compatibility claim. Different games expose different camera and input interfaces. A normal flat monitor cannot reproduce the stereoscopic optics or field of view of a physical VR headset, but a VR application's rendered eye view can be mirrored to a normal screen.

## Architecture

See [SPEC.md](SPEC.md) for the architecture, controller model, safety requirements, milestones and compatibility limitations. See [TRACKING_STREAM_V1.md](docs/TRACKING_STREAM_V1.md) for the first bridge protocol.

## Development principles

- Keep tracking independent from game-specific integrations.
- Process camera frames locally by default.
- Make gestures configurable and calibrated.
- Never leave virtual keys or buttons stuck after tracking loss.
- Provide a visible emergency stop before enabling real input.
- Do not bypass anti-cheat, modify protected game clients or exploit games.

## License

License not yet selected.
