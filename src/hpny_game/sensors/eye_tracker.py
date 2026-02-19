#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Face-pointer tracker – ổn định hơn iris tracker.

Chiến lược:
  1. Tracking HEAD DIRECTION thay vì iris (ổn định hơn nhiều)
  2. Dùng 6 landmark ổn định: mũi, cằm, trán, 2 má, điểm giữa mắt
  3. Kalman filter 2D → loại bỏ jitter, cực mượt
  4. Chạy trong background thread → không block game loop
  5. Dwell-to-hit (nhìn vào pháo đủ DWELL_TIME_MS → hit)
"""

import cv2
import numpy as np
import threading

try:
    from mediapipe.python.solutions import face_mesh as mp_face_mesh
    MEDIAPIPE_OK = True
except ImportError:
    MEDIAPIPE_OK = False

# ── Landmark indices (FaceMesh 468-point model) ─────────────────────
#   Các điểm cực kỳ ổn định, ít bị ảnh hưởng bởi biểu cảm
STABLE_LANDMARKS = {
    "nose_tip":   1,    # mũi
    "glabella":   168,  # điểm giữa 2 lông mày
    "forehead":   10,   # trán trên
    "chin":       152,  # cằm
    "left_cheek": 234,  # má trái
    "right_cheek": 454,  # má phải
}

# Kalman parameters (tuned for face tracking)
_Q = 1e-3   # process noise  – nhỏ → tin mô hình hơn (mượt hơn)
_R = 5e-2   # measurement noise – lớn → lọc nhiều hơn


class Kalman1D:
    """Simple scalar Kalman filter (position + velocity)."""

    def __init__(self, q=_Q, r=_R):
        # State: [position, velocity]
        self.x = np.array([0.5, 0.0], dtype=float)
        self.P = np.eye(2, dtype=float) * 1.0
        self.F = np.array([[1, 1], [0, 1]], dtype=float)  # transition
        self.H = np.array([[1, 0]], dtype=float)           # measurement
        self.Q = np.array([[q, 0], [0, q * 10]], dtype=float)
        self.R = np.array([[r]], dtype=float)

    def update(self, z):
        # Predict
        self.x = self.F @ self.x
        self.P = self.F @ self.P @ self.F.T + self.Q
        # Update
        S = self.H @ self.P @ self.H.T + self.R
        K = self.P @ self.H.T @ np.linalg.inv(S)
        self.x += K.flatten() * (z - (self.H @ self.x)[0])
        self.P = (np.eye(2) - K @ self.H) @ self.P
        return self.x[0]  # return filtered position

    def predict(self):
        return (self.F @ self.x)[0]


class FacePointerTracker:
    """
    Dùng hướng đầu (head pointing) để điều khiển con trỏ.
    Interface tương thích 100% với HandTracker.
    """

    def __init__(self, detection_confidence=0.8, tracking_confidence=0.7):
        if not MEDIAPIPE_OK:
            raise RuntimeError("MediaPipe not found. pip3 install mediapipe")

        self._face_mesh = mp_face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=1,
            refine_landmarks=False,       # không cần iris → nhanh hơn
            min_detection_confidence=detection_confidence,
            min_tracking_confidence=tracking_confidence,
        )

        self.cap = None
        self.frame = None
        self._lock = threading.Lock()

        # ── Kalman filters (x và y riêng biệt) ──────────────────────
        self._kf_x = Kalman1D(q=_Q, r=_R)
        self._kf_y = Kalman1D(q=_Q, r=_R)

        # ── Output position (protected by lock) ──────────────────────
        self._pos_x = 0.5   # normalised [0, 1]
        self._pos_y = 0.5
        self._face_found = False

        # ── Calibration (centre + scale, updated via EMA) ────────────
        # Mỗi user có vị trí đầu khác nhau – tự động cân chỉnh
        self._centre_x = 0.5   # expected centre of head when looking at centre
        self._centre_y = 0.5
        self._scale_x = 0.10  # how much head shift = full screen width
        self._scale_y = 0.07
        self._cal_alpha = 0.002  # EMA speed for calibration (rất chậm)

        # ── Threading ────────────────────────────────────────────────
        self._running = False
        self._thread = None

        print("✓ Face-pointer tracker ready (head-pointing + Kalman filter)")

    # ── Camera / thread ────────────────────────────────────────────────
    def start_camera(self, camera_id=0, width=640, height=480):
        self.cap = cv2.VideoCapture(camera_id)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH,  width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        if not self.cap.isOpened():
            raise RuntimeError("Cannot open camera")

        self._running = True
        self._thread = threading.Thread(
            target=self._capture_loop, daemon=True, name="FaceCapture")
        self._thread.start()

    def _capture_loop(self):
        """Background thread: đọc frame + chạy FaceMesh liên tục."""
        while self._running:
            ok, raw = self.cap.read()
            if not ok:
                continue

            frame = cv2.flip(raw, 1)
            h, w, _ = frame.shape

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            result = self._face_mesh.process(rgb)

            if result.multi_face_landmarks:
                lm = result.multi_face_landmarks[0].landmark
                self._process(lm, frame, w, h)
            else:
                with self._lock:
                    self._face_found = False
                cv2.putText(frame, "No face – bring face into camera",
                            (10, 30), cv2.FONT_HERSHEY_SIMPLEX,
                            0.6, (0, 80, 255), 2)

            with self._lock:
                self.frame = frame

    def _process(self, lm, frame, w, h):
        """Tính head-pointer position từ nhiều landmark ổn định."""

        # ── 1. Lấy toạ độ các điểm ổn định ──────────────────────────
        pts_x, pts_y = [], []
        coords = {}
        for name, idx in STABLE_LANDMARKS.items():
            x, y = lm[idx].x, lm[idx].y
            pts_x.append(x)
            pts_y.append(y)
            coords[name] = (x, y)

        # ── 2. Tính centroid (trọng tâm của các điểm) ────────────────
        raw_x = float(np.mean(pts_x))
        raw_y = float(np.mean(pts_y))

        # ── 3. Auto-calibration (EMA cực chậm – ~5 phút mới đáng kể) ─
        a = self._cal_alpha
        self._centre_x = self._centre_x * (1 - a) + raw_x * a
        self._centre_y = self._centre_y * (1 - a) + raw_y * a

        # ── 4. Tính offset so với centre, chuẩn hoá về [0, 1] ────────
        # Khi đầu thẳng → cursor ở giữa màn hình
        norm_x = 0.5 + (raw_x - self._centre_x) / (self._scale_x * 2)
        norm_y = 0.5 + (raw_y - self._centre_y) / (self._scale_y * 2)

        # Clamp
        norm_x = max(0.0, min(1.0, norm_x))
        norm_y = max(0.0, min(1.0, norm_y))

        # ── 5. Kalman filter ──────────────────────────────────────────
        kx = self._kf_x.update(norm_x)
        ky = self._kf_y.update(norm_y)

        kx = max(0.0, min(1.0, kx))
        ky = max(0.0, min(1.0, ky))

        with self._lock:
            self._pos_x = kx
            self._pos_y = ky
            self._face_found = True

        # ── 6. Vẽ overlay ─────────────────────────────────────────────
        self._draw_overlay(frame, coords, w, h, raw_x, raw_y, kx, ky)

    def _draw_overlay(self, frame, coords, w, h, raw_x, raw_y, kx, ky):
        """Vẽ các điểm landmark và cursor lên camera preview."""

        # Vẽ 6 điểm landmark bằng màu sắc
        colors = {
            "nose_tip":    (0,   220, 255),
            "glabella":    (255, 200, 0),
            "forehead":    (0,   255, 150),
            "chin":        (0,   150, 255),
            "left_cheek":  (200, 0,   255),
            "right_cheek": (200, 0,   255),
        }
        for name, (lx, ly) in coords.items():
            px, py = int(lx * w), int(ly * h)
            cv2.circle(frame, (px, py), 4, colors.get(
                name, (255, 255, 255)), -1)

        # Vẽ centroid (raw)
        cx_px = int(raw_x * w)
        cy_px = int(raw_y * h)
        cv2.circle(frame, (cx_px, cy_px), 6, (255, 255, 255), -1)

        # Vẽ cursor sau Kalman (mượt)
        kx_px = int(kx * w)
        ky_px = int(ky * h)
        cv2.drawMarker(frame, (kx_px, ky_px), (0, 255, 0),
                       cv2.MARKER_CROSS, 20, 2)

        # Status
        cv2.putText(frame, f"ptr({kx:.2f},{ky:.2f})",
                    (8, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 200, 200), 1)
        cv2.putText(frame, "HEAD POINTING",
                    (8, frame.shape[0] - 8), cv2.FONT_HERSHEY_SIMPLEX,
                    0.45, (0, 220, 255), 1)

    # ── Public interface (same as HandTracker) ─────────────────────────
    def update(self):
        """No-op – background thread handles everything."""
        pass

    def get_hand_position(self, game_w, game_h):
        """Trả về vị trí con trỏ trên màn hình game."""
        if not self._face_found:
            return None
        with self._lock:
            gx, gy = self._pos_x, self._pos_y
        return (int(gx * game_w), int(gy * game_h))

    def is_click_triggered(self):
        """EyeTracker/FaceTracker không tạo click – dwell trong Game xử lý."""
        return False

    @property
    def is_clicking(self):
        return False

    @property
    def is_blinking(self):
        return False

    def get_camera_frame(self):
        with self._lock:
            return self.frame

    def release(self):
        self._running = False
        if self._thread:
            self._thread.join(timeout=1.5)
        if self.cap:
            self.cap.release()
        if hasattr(self, '_face_mesh'):
            self._face_mesh.close()


# ── Backward-compatible alias ──────────────────────────────────────────
EyeTracker = FacePointerTracker
