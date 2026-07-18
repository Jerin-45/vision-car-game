import cv2
import numpy as np

from hand_tracker import HandTracker
from game import CarDrivingGame


def main():
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    if not cap.isOpened():
        print("Could not open webcam. Check your camera connection/permissions.")
        return

    tracker = HandTracker(max_hands=1)
    game = CarDrivingGame(width=500, height=700)

    print("Controls: move your hand LEFT / RIGHT in front of the camera to steer.")
    print("Press 'q' to quit, 'r' to restart after game over.")

    while True:
        success, frame = cap.read()
        if not success:
            print("Could not read from webcam.")
            break

        frame = cv2.flip(frame, 1)
        frame, landmarks = tracker.find_hand(frame)

        hand_x_ratio = None
        ix, iy = tracker.get_index_finger_position(landmarks)
        if ix is not None:
            hand_x_ratio = ix / frame.shape[1]
            cv2.circle(frame, (ix, iy), 10, (255, 0, 255), -1)

        game.update_car_position(hand_x_ratio)
        game.update_obstacles()
        game_canvas = game.draw()

        cam_h = game_canvas.shape[0]
        cam_w = int(frame.shape[1] * (cam_h / frame.shape[0]))
        cam_resized = cv2.resize(frame, (cam_w, cam_h))

        combined = np.hstack((game_canvas, cam_resized))
        cv2.imshow("Hand Gesture Car Driving Game", combined)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('r') and game.game_over:
            game.reset()

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
