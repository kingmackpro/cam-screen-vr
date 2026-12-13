# WebcamVR

Turn a regular PC game into a more immersive, camera-controlled experience using a webcam and a normal monitor.

WebcamVR has two complementary goals:

- **Screen Window mode:** head-tracked perspective on a normal display, creating a 3D-window effect where a game or 3D scene exposes a suitable camera/rendering interface.
- **Motion Control mode:** use head, hand and body tracking to drive a configurable virtual controller and game-specific input profiles.

> **Project status:** Early planning. The repository currently contains the initial technical specification; no working tracking or game integration is implemented yet.

## First targets

1. Linux-first webcam tracking and virtual controller visualizer.
2. Minecraft Java Edition input profile.
3. Roblox desktop input profile, subject to experience-specific compatibility and platform rules.
4. Standalone head-tracked 3D-window demo.
5. Research into OpenXR integration as a separate future track.

"Any game" is a long-term goal, not a current compatibility claim. Different games expose different camera and input interfaces. A normal flat monitor also cannot reproduce the stereoscopic optics or field of view of a VR headset.

## Development specification

See [SPEC.md](SPEC.md) for the architecture, controller model, safety requirements, milestones and compatibility limitations.

## Development principles

- Keep tracking independent from game-specific integrations.
- Process camera frames locally by default.
- Make gestures configurable and calibrated.
- Never leave virtual keys or buttons stuck after tracking loss.
- Provide a visible emergency stop.
- Do not bypass anti-cheat, modify protected game clients or exploit games.

## License

License not yet selected.
