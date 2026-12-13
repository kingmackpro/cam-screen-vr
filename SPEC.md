# WebcamVR — Technical Specification

**Status:** Draft v0.1  
**Repository:** [kingmackpro/cam-screen-vr](https://github.com/kingmackpro/cam-screen-vr)  
**Initial platform:** Linux (Fedora Kinoite)  
**Initial game target:** Minecraft Java Edition  
**Secondary target:** Roblox desktop

## 1. Vision

WebcamVR turns a regular PC game into a more immersive, camera-controlled experience using a normal monitor and one or more cameras. It combines head-tracked screen perspective with body/hand gestures mapped to familiar game controls.

The project has two complementary modes:

- **Screen Window mode:** head position changes the rendered viewpoint, creating a 3D-window/fish-tank effect in applications that expose a suitable 3D scene or camera.
- **Motion Control mode:** head, hand and body movements are interpreted as game inputs. Games receive ordinary keyboard/mouse/controller inputs through explicit adapters or supported input interfaces.

These modes should be usable independently or together.

## 2. Non-goals and important limitations

- A normal flat monitor cannot reproduce a headset's separate left/right optical views, full field of view, or true stereoscopic display.
- Webcam tracking alone does not provide depth-accurate 6DoF tracking. Depth is estimated and must be treated as approximate.
- There is no universal way to rewrite every game's renderer or camera. Screen Window mode requires a game-specific camera/rendering integration or a supported 3D runtime.
- "Any game" is a long-term compatibility goal, not a v0.1 promise. Initial support is limited to explicitly tested profiles.
- The project must not bypass anti-cheat, exploit game clients, or interfere with protected processes. If a game disallows input automation, that adapter must remain disabled.
- The first release is not a replacement for a certified VR headset and must not claim full OpenXR headset compatibility.

## 3. Initial user experience

1. User launches WebcamVR and selects a camera.
2. The app previews the camera and tracking landmarks.
3. User performs a short calibration: neutral head position, shoulder width, hand positions and comfortable movement bounds.
4. The app shows a virtual controller overlay with live axes and button states.
5. User selects a game profile (initially Minecraft Java).
6. User tests inputs in a safe calibration screen before enabling game input.
7. User can pause tracking instantly and reset calibration.

## 4. Architecture

Keep perception, interpretation and game integration separate.

```text
Camera(s)
   |
   v
Tracking backend
   |-- face/head landmarks
   |-- hand landmarks
   |-- body pose
   v
Normalized tracking state
   |
   v
Movement + gesture interpreter
   |
   v
Virtual controller state
   |-- left/right axes
   |-- triggers and grips
   |-- face/menu buttons
   |-- head pose
   v
Input router
   |-- desktop input backend
   |-- game-specific adapters
   |-- future OpenXR research backend
   v
Game

Tracking state --------------------> Screen Window renderer
                                      (where a 3D camera integration exists)
```

### Suggested modules

- `tracking/`: camera capture and tracking backends.
- `tracking/head/`: head pose estimation and calibration.
- `tracking/hands/`: hand landmarks and gesture primitives.
- `tracking/body/`: body pose and lean/crouch estimation.
- `controller/`: normalized axes, button states and gesture mapping.
- `input/`: safe, pluggable input backends with an emergency stop.
- `rendering/screen_mode/`: head-tracked projection experiments.
- `integrations/minecraft/`: Minecraft Java profile and optional mod/plugin bridge.
- `integrations/roblox/`: documented, permitted desktop input profile; no client modification or exploit.
- `ui/`: calibration, preview, diagnostics and settings.
- `tests/`: unit and integration tests.

## 5. Normalized controller model

All tracking backends must produce the same controller data model, independent of the camera or game.

- Head: yaw, pitch, roll, normalized X/Y position, confidence.
- Left/right hand: normalized X/Y position, estimated depth when available, confidence.
- Body: lean X/Y, crouch estimate, confidence.
- Left/right stick: X/Y in range [-1.0, 1.0].
- Analog triggers: range [0.0, 1.0].
- Buttons: boolean states for A, B, X, Y, menu, left/right grip, left/right trigger, stick clicks and configurable actions.
- Every sample includes a monotonic timestamp and tracking confidence.

Low-confidence or missing tracking must not cause uncontrolled input. The controller should release held buttons after a configurable short timeout and show a tracking-lost warning.

## 6. Gesture and movement rules

- Gestures must be configurable and calibrated per user.
- Use hysteresis, debounce and smoothing to prevent button flicker.
- Prefer deliberate gestures with clear start/end states over ambiguous poses.
- Never bind a dangerous or high-impact action to an easily triggered gesture by default.
- Provide a visible mapping editor and a "test without sending input" mode.
- Include a global pause/kill switch that releases all virtual inputs immediately.

Suggested default mapping (all configurable):

| Physical signal | Virtual control |
|---|---|
| Head yaw/pitch | View direction |
| Head translation | Screen Window viewpoint offset |
| Left-hand position | Left stick |
| Right-hand position | Right stick / pointer |
| Left-hand fist | Left grip |
| Right-hand fist | Right grip |
| Right-hand pinch | Right trigger |
| Left-hand pinch | Left trigger |
| Deliberate configured gesture | A/B/X/Y or menu |
| Body crouch | Crouch action |

## 7. Game profiles

### Minecraft Java Edition (first target)

Start with a configurable keyboard/mouse profile. Map normalized controls to the user's configured Minecraft keybinds. Investigate a small optional Fabric/NeoForge mod only if it is needed for camera control or a more reliable in-game bridge. Do not assume that external mouse movement alone can provide off-axis 3D projection.

Candidate default actions:

- Left stick: movement keys.
- Right stick/head yaw and pitch: camera look (with sensitivity and recenter controls).
- Trigger: attack/use.
- Configurable button: jump, sneak, sprint, inventory and hotbar actions.

### Roblox desktop (second target)

Start with documented standard desktop controls and a user-configurable profile. Experiences can override controls, use custom interaction systems, or restrict automation, so compatibility must be tested per experience. Do not inject code into Roblox, modify its client, bypass anti-cheat, or promise universal compatibility.

## 8. Screen Window rendering

This is separate from input control.

- Prototype off-axis perspective math in a standalone 3D test scene first.
- Use calibrated screen dimensions, approximate eye position and camera-to-screen distance.
- Render the frustum from the tracked viewpoint.
- Add smoothing and recentering to reduce jitter.
- Integrate with a game only when the game exposes a supported camera/mod/plugin interface or a compatible runtime path.

## 9. Platform strategy

- **v0.1:** Linux-first development and camera diagnostics.
- **v0.2:** Linux input backend and Minecraft Java profile.
- **Later:** Windows backend and broader game profiles.
- **Later research:** OpenXR runtime/device emulation. This is not a prerequisite for the initial monitor-based prototype.
- macOS support is not currently committed; camera permissions, input APIs and dependency availability need separate validation.

Use platform abstractions so tracking and controller logic are not tied to Linux.

## 10. Performance and reliability goals

Initial engineering targets, to be measured rather than assumed:

- Camera preview and tracking at 30 FPS where hardware permits.
- Tracking-to-controller update latency target below 100 ms on the development laptop.
- No stuck keys/buttons after camera loss, application exit or emergency stop.
- Graceful fallback when a tracking backend or camera is unavailable.
- Diagnostic display for FPS, latency, confidence and dropped frames.

## 11. Privacy and safety

- Process camera frames locally by default.
- Do not record or upload camera frames unless the user explicitly enables a future feature.
- Show a clear camera-active indicator.
- Provide a pause/stop control that is always accessible without gestures.
- Avoid requiring strenuous or extreme movements; calibration should use comfortable ranges.

## 12. Milestones

### v0.1 — Tracking and controller visualizer

- Camera selection and preview.
- Head, hand and body landmark display.
- FPS and confidence diagnostics.
- Normalized tracking-state data model.
- Virtual controller visualizer (axes and buttons).
- Calibration, recenter and emergency stop.
- Unit tests for coordinate normalization and gesture state transitions.

### v0.2 — Input prototype

- Linux input backend behind an explicit enable switch.
- Configurable keyboard/mouse mapping.
- Test mode that displays intended inputs without sending them.
- Minecraft Java profile.
- Verify reliable release of all held inputs on tracking loss.

### v0.3 — Screen Window demo

- Standalone 3D scene with off-axis projection.
- Camera calibration for screen size and viewing distance.
- Head-position smoothing and recentering.

### v0.4 — Game integrations

- Minecraft-specific camera/interaction experiment.
- Roblox standard desktop profile, tested only in experiences where input automation is permitted.
- Compatibility matrix documenting tested versions and limitations.

### Research track — OpenXR

Evaluate whether a virtual OpenXR device/runtime can provide useful compatibility. Keep this isolated from the core tracking and controller model.

## 13. Definition of done for v0.1

A user can launch the app, select the laptop webcam, see head/hand/body tracking, calibrate, and watch a stable virtual controller respond to movement and gestures. No game input is sent in v0.1. Tracking loss and emergency stop always return all virtual buttons to released state.

## 14. Open technical decisions

- MediaPipe Tasks vs another maintained pose/hand tracking backend.
- Python prototype vs Rust/C++ capture and processing components.
- Camera frame resolution and processing frequency.
- Whether head pose should use face landmarks, a dedicated head-pose estimator, or both.
- Best Linux input backend and its permission model.
- Whether Minecraft integration should use a mod, an external input profile, or both.
