# Firecracker Smash 🧨 - Lunar New Year Hand & Eye Tracking Game

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![Pygame](https://img.shields.io/badge/UI-Pygame-green.svg)](https://www.pygame.org/)
[![MediaPipe](https://img.shields.io/badge/AI-MediaPipe-orange.svg)](https://mediapipe.dev/)
[![OpenCV](https://img.shields.io/badge/CV-OpenCV-red.svg)](https://opencv.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**Firecracker Smash** is a modern game project that blends traditional Vietnamese Lunar New Year culture with cutting-edge AI technology. Instead of using a keyboard or mouse, you control the game with your hands and eyes via the camera.

---

## 🌟 Highlights

- ✋ **Hand Tracking**: Precise finger control powered by Google MediaPipe.
- 👁️ **Eye Tracking**: Unique head-pointing navigation with dwell-time activation.
- 🧨 **Zero External Assets**: All sounds and visuals are generated entirely via code (Procedural generation) — extremely lightweight and high-performance.
- 🎨 **Visual Effects**: Advanced particle systems, explosion animations, and vibrant graphics capturing the festive atmosphere.
- 🚀 **Optimized**: Smooth performance optimized for macOS (Intel & Apple Silicon).

---

## 🎮 Gameplay Features

### Firecracker Types
| Type | Color | Score | Duration |
| :--- | :---: | :---: | :--- |
| **Traditional Firecracker** | 🔴 Red | +10 | 2.0s |
| **Fortune Firecracker** | 🟡 Gold | +30 | 1.5s |
| **Dud Firecracker** | ⚫ Black | -5 | 2.5s |

### Challenges
- **60s Blitz**: Challenge yourself to get the highest score within one minute.
- **Difficulty Scaling**: The game automatically difficulty levels up (increasing firecracker count and spawn speed) as you progress.

---

## 🛠️ Installation

### 1. System Requirements
- Python 3.10 or 3.11
- Working Webcam

### 2. Setup Steps
Clone the repository and install the required dependencies:

```bash
git clone https://github.com/yourusername/hpny_game.git
cd hpny_game
pip install -r requirements.txt
```

*Note: For macOS users, ensure you grant Camera permissions to your Terminal or IDE when prompted.*

---

## 🚀 How to Play

### Launch the Game
```bash
python run_game.py
```

### Controls
- **Movement (Cursor)**: Move your **index finger** or move your **head** (when in Eye Tracking mode).
- **Smash (Action)**:
  - **Hand Mode**: **Pinch** your thumb and index finger together.
  - **Eye Mode**: Dwell the cursor on the target for approximately 0.2s.
- **ESC**: Exit the game.
- **R**: Restart the game when the timer ends.

---

## 📂 Project Structure

```text
hpny_game/
├── src/
│   └── hpny_game/
│       ├── core/       # Engine & Game Logic processing
│       ├── entities/   # Firecracker & Particle management
│       ├── sensors/    # AI Trackers (Hand & Eye Tracking)
│       ├── utils/      # Sound generation & Helpers
│       └── main.py     # Main Entry Point
├── run_game.py         # Root execution file
├── config.py           # Game parameter configurations
├── pyproject.toml      # Project packaging info
└── players_data.json   # High score storage
```

---

## 🔧 Troubleshooting

- **Camera Issues**: Check Privacy settings on macOS or adjust the `camera_id` in `config.py`.
- **Latency/Lag**: Ensure no other applications are heavily using the webcam.
- **Audio Issues**: If you experience problems with the `pygame mixer`, try installing `pygame-ce` (Community Edition).

---

## 🤝 Contributing
Contributions to improve the game are welcome!
1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License
This project is licensed under the **MIT License**.

---

## 🎊 Acknowledgments
Special thanks to the **MediaPipe** and **Pygame** communities for providing the incredible tools that made this project possible.

**Happy Lunar New Year!** 🧨🎉 Enjoy the game and try to set a new record!
