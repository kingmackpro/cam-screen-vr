# WebcamVR

Turn a regular PC game into a more immersive, camera-controlled experience using a webcam and a normal monitor.

WebcamVR has two complementary modes:

- **Screen Window mode:** head-tracked perspective on a normal display, creating a 3D-window effect in a game or 3D scene that exposes a suitable camera/rendering interface.
- **Motion Control mode:** head, hand and body tracking drive a configurable virtual controller and game-specific input profiles.

> **Current status: v0.1 prototype.** The first implementation provides a webcam preview, MediaPipe Holistic landmark tracking, and a visual-only virtual controller. It does not send keyboard/mouse events or connect to games yet.

## v0.1 features

- Camera selection with `--camera`.
- Face, pose and both-hand landmark visualization.
- Virtual left/right sticks, pinch triggers and fist/grip indicators.
- FPS and tracking status overlay.
- Safe visual-only mode: no game inputs are emitted.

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

On Fedora Kinoite, install host camera permissions / device support through the system's supported package workflow. Make sure your user can access `/dev/video0` (usually via the `video` group), then log out and back in after group changes.

## Run

```bash
source .venv/bin/activate
webcamvr
```

Choose another camera index if needed:

```bash
webcamvr --camera 1
```

Press **Q** or **Esc** in the preview window to quit. If the camera cannot be opened, check the index and camera permissions.

## Tests

```bash
pytest
```

## First targets

1. Linux-first webcam tracking and virtual controller visualizer.
2. Minecraft Java Edition input profile.
3. Roblox desktop input profile, subject to experience-specific compatibility and platform rules.
4. Standalone head-tracked 3D-window demo.
5. Research into OpenXR integration as a separate future track.

"Any game" is a long-term compatibility goal, not a current compatibility claim. Different games expose different camera and input interfaces. A normal flat monitor also cannot reproduce the stereoscopic optics or field of view of a VR headset.

## Architecture

See [SPEC.md](SPEC.md) for the architecture, controller model, safety requirements, milestones and compatibility limitations.

## Development principles

- Keep tracking independent from game-specific integrations.
- Process camera frames locally by default.
- Make gestures configurable and calibrated.
- Never leave virtual keys or buttons stuck after tracking loss.
- Provide a visible emergency stop before enabling real input.
- Do not bypass anti-cheat, modify protected game clients or exploit games.

## License

License not yet selected.
