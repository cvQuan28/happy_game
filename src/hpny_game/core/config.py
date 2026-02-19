#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Configuration file for Firecracker Game
"""

# Screen settings
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60
GAME_DURATION = 60000  # 60 seconds in milliseconds

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (220, 20, 60)
GOLD = (255, 215, 0)
GRAY = (128, 128, 128)
BG_COLOR = (20, 30, 50)
TEXT_COLOR = (255, 255, 255)
ORANGE = (255, 140, 0)
YELLOW = (255, 255, 100)
GREEN = (0, 255, 0)
BLUE = (0, 150, 255)

# Firecracker types configuration
FIRECRACKER_TYPES = {
    'red': {
        'color': RED,
        'points': 10,
        'lifetime': 2000,  # milliseconds
        'probability': 0.6,
        'sound_freq': 440  # A4 note
    },
    'gold': {
        'color': GOLD,
        'points': 30,
        'lifetime': 1500,
        'probability': 0.2,
        'sound_freq': 880  # A5 note (higher pitch)
    },
    'bad': {
        'color': GRAY,
        'points': -5,
        'lifetime': 2500,
        'probability': 0.2,
        'sound_freq': 220  # A3 note (lower pitch)
    }
}

# Hand tracking settings
HAND_DETECTION_CONFIDENCE = 0.7
HAND_TRACKING_CONFIDENCE = 0.5
MAX_NUM_HANDS = 1

# Camera settings
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480
CAMERA_FPS = 30

# Eye tracking – dwell duration to "hit" a firecracker (ms)
DWELL_TIME_MS = 600

# Levels configuration
LEVELS = [
    {
        "id": 1,
        "name": "Khởi đầu (Dễ)",
        "target_score": 100,
        "spawn_interval": 1200,
        "lifetime_mult": 2.0,      # Pháo hiển thị rất lâu
        "duration": 30000,
    },
    {
        "id": 2,
        "name": "Tăng tốc (Vừa)",
        "target_score": 300,
        "spawn_interval": 900,
        "lifetime_mult": 1.2,      # Pháo hiển thị vừa
        "duration": 45000,
    },
    {
        "id": 3,
        "name": "Thử thách (Khó)",
        "target_score": 600,
        "spawn_interval": 600,
        "lifetime_mult": 0.8,      # Pháo hiển thị nhanh
        "duration": 60000,
    },
    {
        "id": 4,
        "name": "Chuyên gia (Rất khó)",
        "target_score": 1000,
        "spawn_interval": 400,
        "lifetime_mult": 0.6,      # Pháo hiển thị rất nhanh
        "duration": 60000,
    },
    {
        "id": 5,
        "name": "Huyền thoại (Cực khó)",
        "target_score": 1500,
        "spawn_interval": 300,
        "lifetime_mult": 0.4,      # Pháo hiển thị cực nhanh
        "duration": 90000,
    }
]
