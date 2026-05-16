# 🤖 VLA Agent — ROS2 + Gazebo + Gemini Robotics

A Vision-Language-Action (VLA) agent that connects a simulated TurtleBot3 robot in Gazebo to Google's **Gemini Robotics ER** model. The robot captures images from its onboard camera, sends them to Gemini with a natural language instruction, and executes the AI-generated movement commands in real time.

---

## 📽️ Demo

> Robot receives instruction → captures camera image → Gemini analyzes the scene → robot moves

```
[VLA] Escribe instrucción para el robot (Enter para ejecutar):
> ve hacia el área más despejada

[INFO] Enviando imagen a Gemini Robotics...
[INFO] Gemini dice: {'action': 'forward', 'duration': 2.0, 'reason': 'el camino central está despejado de obstáculos inmediatos'}
[INFO] Ejecutando: forward por 2.0s
[INFO] Movimiento completado.
```

---

## 🧠 Architecture

```
Gazebo (TurtleBot3 Waffle)
        │
        │  /camera/image_raw  (ROS2 topic)
        ▼
  vla_agent_node.py
        │
        ├─ 1. Capture image from camera topic
        ├─ 2. Send image + user prompt → Gemini Robotics ER 1.6
        ├─ 3. Gemini returns: {"action": "forward", "duration": 2.0, "reason": "..."}
        └─ 4. Publish to /cmd_vel → robot moves
```

---

## 🛠️ Tech Stack

| Technology | Version | Role |
|---|---|---|
| ROS2 Humble | Humble Hawksbill | Robot middleware & topic communication |
| Gazebo Classic | 11.x | 3D simulation environment |
| TurtleBot3 Waffle | — | Simulated robot with RGB camera |
| Python | 3.10 | Main agent language |
| google-genai SDK | Latest | Official Gemini API client |
| Gemini Robotics ER | 1.6-preview | Vision-Language-Action model |
| OpenCV (cv2) | 4.x | Image capture and saving |
| cv_bridge | ROS2 | ROS2 ↔ OpenCV image conversion |
| Ubuntu | 22.04 LTS | Required OS for ROS2 Humble |

---

## ✅ Prerequisites

- Ubuntu 22.04 LTS
- ROS2 Humble installed ([official docs](https://docs.ros.org/en/humble/Installation.html))
- A Gemini API Key from [aistudio.google.com](https://aistudio.google.com)

---

## 📦 Installation

### 1. Install TurtleBot3 and Gazebo packages

```bash
sudo apt update
sudo apt install -y ros-humble-turtlebot3* ros-humble-gazebo-ros-pkgs
```

### 2. Add environment variables to ~/.bashrc

```bash
echo "export TURTLEBOT3_MODEL=waffle" >> ~/.bashrc
echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc
source ~/.bashrc
```

### 3. Install Python dependencies

```bash
pip install google-genai opencv-python
pip install "numpy<2" --force-reinstall
```

> ⚠️ NumPy 2.x is incompatible with ROS2 Humble's cv_bridge. Downgrading is required.

### 4. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/vla-ros2-gazebo-gemini.git
cd vla-ros2-gazebo-gemini
```

### 5. Set up your API Key

```bash
cp .env.example .env
```

Edit `.env` and add your Gemini API key:

```
GEMINI_API_KEY=your_api_key_here
```

### 6. Create the captures folder

```bash
mkdir -p captures
```

---

## 🚀 Running the Project

You need **3 terminals** open simultaneously.

### Terminal 1 — Launch Gazebo

```bash
source /opt/ros/humble/setup.bash
export TURTLEBOT3_MODEL=waffle
ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py
```

Wait until the Gazebo window opens and the robot is visible.

### Terminal 2 — Verify the camera topic

```bash
source /opt/ros/humble/setup.bash
ros2 topic list | grep camera
```

You should see `/camera/image_raw`. If not, Gazebo isn't running correctly.

### Terminal 3 — Run the VLA Agent

```bash
source /opt/ros/humble/setup.bash
python3 vla_agent_node.py
```

When you see `VLA Agent listo.`, type your instruction and press Enter:

```
[VLA] Escribe instrucción para el robot (Enter para ejecutar):
> gira a la izquierda y avanza
```

---

## 📁 Project Structure

```
vla-ros2-gazebo-gemini/
├── vla_agent_node.py    # Main VLA agent node
├── captures/            # Images captured by the robot (git-ignored)
│   └── .gitkeep
├── .env.example         # Environment variables template
├── .gitignore
└── README.md
```

---

## ⚙️ How It Works

1. The agent subscribes to `/camera/image_raw` and stores the latest frame.
2. When the user types an instruction, the current frame is saved to `captures/` with a timestamp.
3. The image and instruction are sent to **Gemini Robotics ER 1.6** via the `google-genai` SDK.
4. Gemini returns a JSON response:
   ```json
   {"action": "forward", "duration": 2.0, "reason": "clear path ahead"}
   ```
5. The node publishes a `Twist` message to `/cmd_vel` for the specified duration, then stops.

---

## 🔧 Troubleshooting

| Error | Cause | Fix |
|---|---|---|
| `AttributeError: _ARRAY_API not found` | NumPy 2.x incompatible with cv_bridge | `pip install "numpy<2" --force-reinstall` |
| `429 RESOURCE_EXHAUSTED` | Gemini free tier rate limit | Wait ~60 seconds and try again |
| `404 NOT_FOUND` | Model name unavailable for your key | Run `python3 -c "from google import genai; c = genai.Client(api_key='KEY'); [print(m.name) for m in c.models.list()]"` |
| `/camera/image_raw` not found | Gazebo not running or wrong model | Verify `TURTLEBOT3_MODEL=waffle` is exported |

---

## 📄 License

MIT License — feel free to use, modify and distribute.

---

## 🙌 Acknowledgements

- [ROS2 Humble](https://docs.ros.org/en/humble/)
- [TurtleBot3](https://emanual.robotis.com/docs/en/platform/turtlebot3/overview/)
- [Google Gemini API](https://ai.google.dev/)
- [Gemini Robotics](https://deepmind.google/technologies/gemini-robotics/)
