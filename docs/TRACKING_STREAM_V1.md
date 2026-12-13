# WebcamVR local tracking stream

Protocol name: `webcamvr.tracking`  
Current version: `1`  
Transport: UDP datagrams, default destination `127.0.0.1:4242`  
Encoding: UTF-8 JSON, one complete JSON object per datagram.

## Start the publisher

With the project environment active:

```bash
webcamvr --stream
```

Optional destination:

```bash
webcamvr --stream --stream-host 127.0.0.1 --stream-port 4242
```

Streaming is opt-in. Without `--stream`, WebcamVR does not open a network socket.
The publisher sends only to the configured destination. The default is loopback,
so packets do not leave the local machine.

## Packet shape

```json
{
  "protocol": "webcamvr.tracking",
  "version": 1,
  "sequence": 42,
  "timestamp": 1234.567,
  "tracking_ok": true,
  "head": {
    "center": {"x": 0.5, "y": 0.4, "z": -0.02, "visibility": 1.0},
    "face_anchors": {
      "1": {"x": 0.5, "y": 0.3, "z": -0.01, "visibility": 1.0}
    }
  },
  "body": {
    "11": {"x": 0.4, "y": 0.4, "z": 0.0, "visibility": 0.99}
  },
  "hands": {
    "left": [{"x": 0.4, "y": 0.5, "z": 0.0, "visibility": 1.0}],
    "right": []
  },
  "controllers": {
    "left_stick": [0.1, -0.2],
    "right_stick": [0.0, 0.0],
    "left_trigger": 0.0,
    "right_trigger": 0.8,
    "left_grip": false,
    "right_grip": false,
    "buttons": {"a": false, "b": false, "x": false, "y": false, "menu": false}
  }
}
```

The example is abbreviated: `hands.left` and `hands.right` contain all 21
MediaPipe hand landmarks when detected. `face.face_anchors` contains available
landmarks 1, 10, 152, 234 and 454. `body` contains available pose landmarks
0, 11–16, 23 and 24. Landmark coordinates are normalized camera-image
coordinates; they are **not** metres or OpenXR coordinates.

## Receiver requirements

- Ignore packets with an unknown protocol or unsupported version.
- Use `sequence` to detect dropped/reordered datagrams.
- Use `timestamp` for sample age; reject stale tracking rather than extrapolating
  indefinitely.
- When `tracking_ok` is false, immediately invalidate head/hand tracking and
  release all controller buttons and triggers.
- Convert camera coordinates into a calibrated, right-handed OpenXR space.
- Do not treat normalized image depth as metric depth. Calibration is required
  before assigning physical units.
- UDP is intentionally best-effort. A receiver should tolerate packet loss and
  should never block the XR frame loop waiting for a packet.

This is the first transport milestone, not yet an OpenXR runtime. Head orientation,
metric scale, calibration, prediction and a virtual display are follow-up work.
