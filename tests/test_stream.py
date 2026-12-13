import json

from webcamvr.models import Point, TrackingFrame, VirtualController
from webcamvr.stream import PROTOCOL, PROTOCOL_VERSION, tracking_message


def test_tracking_message_is_versioned_and_contains_pose_anchors():
    frame = TrackingFrame(
        timestamp=12.5,
        face=[Point(0.5, 0.4) for _ in range(468)],
        pose=[Point(0.5, 0.5) for _ in range(33)],
        left_hand=[Point(0.4, 0.6) for _ in range(21)],
        right_hand=[Point(0.6, 0.6) for _ in range(21)],
        head_center=Point(0.5, 0.4),
        tracking_ok=True,
    )
    controller = VirtualController(left_trigger=0.25, right_grip=True, tracking_ok=True)

    message = tracking_message(frame, controller, sequence=7)

    assert message["protocol"] == PROTOCOL
    assert message["version"] == PROTOCOL_VERSION
    assert message["sequence"] == 7
    assert message["timestamp"] == 12.5
    assert message["tracking_ok"] is True
    assert set(message["head"]["face_anchors"]) == {"1", "10", "152", "234", "454"}
    assert set(message["body"]) == {"0", "11", "12", "13", "14", "15", "16", "23", "24"}
    assert len(message["hands"]["left"]) == 21
    assert len(message["hands"]["right"]) == 21
    assert message["controllers"]["left_trigger"] == 0.25
    assert message["controllers"]["right_grip"] is True
    json.dumps(message)


def test_missing_tracking_is_explicit_and_controls_are_neutral():
    frame = TrackingFrame(timestamp=1.0, tracking_ok=False)
    controller = VirtualController()
    controller.release_all()

    message = tracking_message(frame, controller, sequence=1)

    assert message["tracking_ok"] is False
    assert message["head"]["center"] is None
    assert message["hands"] == {"left": [], "right": []}
    assert message["controllers"]["left_stick"] == [0.0, 0.0]
    assert message["controllers"]["right_stick"] == [0.0, 0.0]
    assert message["controllers"]["left_trigger"] == 0.0
    assert message["controllers"]["right_trigger"] == 0.0
