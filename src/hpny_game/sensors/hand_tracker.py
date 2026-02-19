#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hand tracking module using MediaPipe - Compatible with v0.10+
"""

import cv2
import numpy as np

# Try to import MediaPipe with fallback
try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    MEDIAPIPE_AVAILABLE = False
    print("Warning: MediaPipe not available")


class HandTracker:
    """Hand tracking using MediaPipe with simple gesture recognition"""

    def __init__(self, detection_confidence=0.7, tracking_confidence=0.5, max_hands=1):
        """Initialize hand tracking"""
        if not MEDIAPIPE_AVAILABLE:
            raise RuntimeError(
                "MediaPipe is not installed. Run: pip3 install mediapipe")

        # Try to use legacy solutions API (more stable)
        try:
            # Import legacy API
            from mediapipe.python.solutions import hands as mp_hands
            from mediapipe.python.solutions import drawing_utils as mp_drawing
            from mediapipe.python.solutions import drawing_styles as mp_drawing_styles

            self.mp_hands = mp_hands
            self.mp_drawing = mp_drawing
            self.mp_drawing_styles = mp_drawing_styles

            self.hands = self.mp_hands.Hands(
                static_image_mode=False,
                max_num_hands=max_hands,
                min_detection_confidence=detection_confidence,
                min_tracking_confidence=tracking_confidence
            )
            print("✓ Using MediaPipe legacy API")

        except (ImportError, AttributeError):
            raise RuntimeError(
                "MediaPipe API not compatible. Please install: pip3 install mediapipe==0.10.9")

        self.cap = None
        self.frame = None
        self.hand_position = None
        self.is_clicking = False
        self.prev_click_state = False

    def start_camera(self, camera_id=0, width=640, height=480):
        """Start camera capture"""
        self.cap = cv2.VideoCapture(camera_id)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        self.cap.set(cv2.CAP_PROP_FPS, 30)

        if not self.cap.isOpened():
            raise RuntimeError("Cannot open camera")

    def update(self):
        """Update hand tracking - read frame and detect hand"""
        if self.cap is None:
            return False

        success, frame = self.cap.read()
        if not success:
            return False

        # Flip frame horizontally for mirror effect
        frame = cv2.flip(frame, 1)
        self.frame = frame

        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Process frame
        results = self.hands.process(rgb_frame)

        # Reset hand position
        self.hand_position = None
        self.prev_click_state = self.is_clicking
        self.is_clicking = False

        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                # Get index finger tip (landmark 8)
                index_tip = hand_landmarks.landmark[8]

                # Get thumb tip (landmark 4)
                thumb_tip = hand_landmarks.landmark[4]

                # Convert normalized coordinates to pixel coordinates
                h, w, _ = frame.shape
                index_x = int(index_tip.x * w)
                index_y = int(index_tip.y * h)
                thumb_x = int(thumb_tip.x * w)
                thumb_y = int(thumb_tip.y * h)

                # Calculate distance between thumb and index finger
                distance = np.sqrt((index_x - thumb_x) **
                                   2 + (index_y - thumb_y)**2)

                # If distance is small, consider it as a "click"
                self.is_clicking = distance < 40

                # Store hand position (index finger tip)
                self.hand_position = (index_x, index_y)

                # Draw hand landmarks on frame
                self.mp_drawing.draw_landmarks(
                    frame,
                    hand_landmarks,
                    self.mp_hands.HAND_CONNECTIONS,
                    self.mp_drawing_styles.get_default_hand_landmarks_style(),
                    self.mp_drawing_styles.get_default_hand_connections_style()
                )

                # Draw circle at index finger tip
                cv2.circle(frame, (index_x, index_y), 10, (0, 255, 0), -1)

                # Draw line between thumb and index if clicking
                if self.is_clicking:
                    cv2.line(frame, (thumb_x, thumb_y),
                             (index_x, index_y), (0, 0, 255), 3)
                    cv2.putText(frame, "CLICK!", (10, 50), cv2.FONT_HERSHEY_SIMPLEX,
                                1, (0, 0, 255), 2)

        return True

    def get_hand_position(self, game_width, game_height):
        """
        Get hand position mapped to game screen coordinates
        Returns (x, y) or None if no hand detected
        """
        if self.hand_position is None:
            return None

        # Get camera dimensions
        if self.frame is None:
            return None

        cam_height, cam_width, _ = self.frame.shape

        # Map camera coordinates to game coordinates
        x = int(self.hand_position[0] * game_width / cam_width)
        y = int(self.hand_position[1] * game_height / cam_height)

        return (x, y)

    def is_click_triggered(self):
        """Check if a new click was triggered (edge detection)"""
        return self.is_clicking and not self.prev_click_state

    def get_camera_frame(self):
        """Get current camera frame for display"""
        return self.frame

    def release(self):
        """Release camera and cleanup"""
        if self.cap is not None:
            self.cap.release()
        if hasattr(self, 'hands'):
            self.hands.close()
