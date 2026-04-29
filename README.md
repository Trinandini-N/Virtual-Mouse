# Virtual-Mouse
🖱️ Virtual Mouse using Hand Gestures

Control your computer mouse using just your hand! This project uses computer vision and hand tracking to move the cursor and perform clicks through simple gestures.

🛠️ Tech Stack
Python
OpenCV
MediaPipe
PyAutoGUI

📦 Installation

1.Clone the repository:
git clone https://github.com/your-username/virtual-mouse.git
cd virtual-mouse

2.Install dependencies:
pip install opencv-python
pip install mediapipe==0.10.8
pip install pyautogui

▶️ Usage

Run the script:
python virtual_mouse.py
Press q to exit the application.

✋ Gesture Controls
| Gesture              | Action       |
| -------------------- | ------------ |
| ☝️ Move index finger | Move cursor  |
| 🤏 Thumb + Index     | Left Click   |
| 🤏 Thumb + Middle    | Right Click  |
| 🤏 Thumb + Ring      | Double Click |
| ✊ Closed Fist       | Screenshot   |


⚙️ How It Works
Uses MediaPipe Hands to detect 21 hand landmarks
Calculates distances between finger tips
Maps hand movement to screen coordinates
Detects gestures based on relative finger positions

Project Structure
├── virtual_mouse.py   # Main script
├── util.py            # Helper functions (distance calculation)
└── README.md


⚠️ Notes
Ensure good lighting for accurate detection
Works best with a single hand
Camera access is required
Disable PyAutoGUI failsafe is already handled in code

💡 Future Improvements
Multi-hand support
Gesture customization
GUI interface
Smooth cursor movement (filtering)






