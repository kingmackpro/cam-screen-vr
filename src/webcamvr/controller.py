"""Convert tracking landmarks into a visual-only virtual controller state."""

from __future__ import annotations

from .models import Point, TrackingFrame, VirtualController


def _distance(a: Point, b: Point) -> float:
    return ((a.x - b.x) ** 2 + (a.y - b.y) ** 2) ** 0.5


def _pinch_amount(hand: list[Point]) -> float:
    # MediaPipe Hands landmark indices: thumb tip=4, index tip=8.
    if len(hand) < 21:
        return 0.0
    distance = _distance(hand[4], hand[8])
    # Pinch is 1.0 when fingertips touch and fades to 0 around 0.12 image width.
    return max(0.0, min(1.0, 1.0 - distance / 0.12))


def _is_fist(hand: list[Point]) -> bool:
    if len(hand) < 21:
        return False
    wrist = hand[0]
    tips = (hand[8], hand[12], hand[16], hand[20])
    # A simple first-pass heuristic; calibration/personalization comes later.
    return sum(_distance(wrist, tip) for tip in tips) / 4 < 0.19


def _hand_stick(hand: list[Point]) -> tuple[float, float]:
    if len(hand) < 21:
        return 0.0, 0.0
    wrist = hand[0]
    # Use wrist displacement from the center of the camera image.
    x = max(-1.0, min(1.0, (wrist.x - 0.5) * 3.0))
    y = max(-1.0, min(1.0, (0.5 - wrist.y) * 3.0))
    return x, y


def controller_from_tracking(frame: TrackingFrame) -> VirtualController:
    """Build a controller snapshot without emitting OS/game input events."""
    state = VirtualController(tracking_ok=frame.tracking_ok)
    if not frame.tracking_ok:
        state.release_all()
        return state

    state.left_stick_x, state.left_stick_y = _hand_stick(frame.left_hand)
    state.right_stick_x, state.right_stick_y = _hand_stick(frame.right_hand)
    state.left_trigger = _pinch_amount(frame.left_hand)
    state.right_trigger = _pinch_amount(frame.right_hand)
    state.left_grip = _is_fist(frame.left_hand)
    state.right_grip = _is_fist(frame.right_hand)
    return state
