from webcamvr.controller import controller_from_tracking
from webcamvr.models import Point, TrackingFrame


def make_hand(center_x: float, center_y: float, pinch_distance: float = 0.02):
    points = [Point(center_x, center_y) for _ in range(21)]
    points[0] = Point(center_x, center_y)
    points[4] = Point(center_x + pinch_distance, center_y)
    points[8] = Point(center_x, center_y)
    return points


def test_missing_tracking_releases_everything():
    frame = TrackingFrame(timestamp=1.0, tracking_ok=False)
    state = controller_from_tracking(frame)
    assert not state.tracking_ok
    assert state.left_trigger == 0.0
    assert state.right_trigger == 0.0
    assert not state.left_grip
    assert not state.right_grip
    assert state.left_stick_x == 0.0


def test_hand_position_maps_to_normalized_stick():
    frame = TrackingFrame(
        timestamp=1.0,
        left_hand=make_hand(0.75, 0.25),
        tracking_ok=True,
    )
    state = controller_from_tracking(frame)
    assert state.left_stick_x == 0.75
    assert state.left_stick_y == 0.75


def test_pinch_maps_to_trigger():
    frame = TrackingFrame(
        timestamp=1.0,
        right_hand=make_hand(0.5, 0.5, pinch_distance=0.0),
        tracking_ok=True,
    )
    state = controller_from_tracking(frame)
    assert state.right_trigger == 1.0
