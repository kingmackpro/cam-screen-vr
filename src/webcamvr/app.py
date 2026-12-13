"""WebcamVR camera, tracking, controller visualizer and optional stream."""

from __future__ import annotations

import argparse
import time

import cv2

from .controller import controller_from_tracking
from .stream import UdpTrackingPublisher
from .tracking import HolisticTracker, TrackingUnavailable
from .visualizer import draw_controller


def parse_args():
    parser = argparse.ArgumentParser(description="WebcamVR tracking visualizer")
    parser.add_argument("--camera", type=int, default=0, help="Camera device index (default: 0)")
    parser.add_argument("--width", type=int, default=1280, help="Requested camera width")
    parser.add_argument("--height", type=int, default=720, help="Requested camera height")
    parser.add_argument("--no-mirror", action="store_true", help="Do not mirror the preview")
    parser.add_argument(
        "--stream",
        action="store_true",
        help="Send tracking packets to a local UDP consumer (default 127.0.0.1:4242)",
    )
    parser.add_argument("--stream-host", default="127.0.0.1", help="Tracking stream destination")
    parser.add_argument("--stream-port", type=int, default=4242, help="Tracking stream UDP port")
    return parser.parse_args()


def main():
    args = parse_args()
    camera = cv2.VideoCapture(args.camera)
    if not camera.isOpened():
        raise SystemExit(
            f"Could not open camera index {args.camera}. Try --camera 1, or check camera permissions."
        )

    camera.set(cv2.CAP_PROP_FRAME_WIDTH, args.width)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, args.height)

    try:
        tracker = HolisticTracker()
    except TrackingUnavailable as exc:
        camera.release()
        raise SystemExit(str(exc)) from exc

    publisher = None
    if args.stream:
        try:
            publisher = UdpTrackingPublisher(args.stream_host, args.stream_port)
            print(f"Streaming tracking data to udp://{args.stream_host}:{args.stream_port}")
        except (OSError, ValueError) as exc:
            tracker.close()
            camera.release()
            raise SystemExit(f"Could not start tracking stream: {exc}") from exc

    previous = time.perf_counter()
    fps = 0.0
    try:
        while True:
            ok, frame = camera.read()
            if not ok:
                print("Camera frame unavailable; stopping safely.")
                break

            if not args.no_mirror:
                frame = cv2.flip(frame, 1)

            tracking, annotated = tracker.process(frame)
            controller = controller_from_tracking(tracking)
            if publisher is not None:
                publisher.publish(tracking, controller)

            now = time.perf_counter()
            elapsed = now - previous
            previous = now
            if elapsed > 0:
                instant_fps = 1.0 / elapsed
                fps = instant_fps if fps == 0 else fps * 0.9 + instant_fps * 0.1

            output = draw_controller(annotated, controller, fps)
            cv2.imshow("WebcamVR - Tracking Visualizer", output)
            key = cv2.waitKey(1) & 0xFF
            if key in (ord("q"), 27):
                break
    finally:
        if publisher is not None:
            publisher.close()
        tracker.close()
        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
