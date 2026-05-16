# 🤖 Agente VLA — ROS2 + Gazebo + Gemini Robotics

Un agente VLA (Vision-Language-Action) que conecta un robot TurtleBot3 simulado en Gazebo con el modelo **Gemini Robotics ER** de Google. El robot captura imágenes desde su cámara integrada, las envía a Gemini junto con una instrucción en lenguaje natural, y ejecuta los comandos de movimiento generados por la IA en tiempo real.

---

## 📽️ Demo

> El robot recibe una instrucción → captura la imagen de su cámara → Gemini analiza la escena → el robot se mueve

```
[VLA] Escribe instrucción para el robot (Enter para ejecutar):
> ve hacia el área más despejada

[INFO] Enviando imagen a Gemini Robotics...
[INFO] Gemini dice: {'action': 'forward', 'duration': 2.0, 'reason': 'el camino central está despejado de obstáculos inmediatos'}
[INFO] Ejecutando: forward por 2.0s
[INFO] Movimiento completado.
```

---

## 🧠 Arquitectura

```
Gazebo (TurtleBot3 Waffle)
        │
        │  /camera/image_raw  (topic ROS2)
        ▼
  vla_agent_node.py
        │
        ├─ 1. Captura imagen del topic de la cámara
        ├─ 2. Envía imagen + instrucción del usuario → Gemini Robotics ER 1.6
        ├─ 3. Gemini responde: {"action": "forward", "duration": 2.0, "reason": "..."}
        └─ 4. Publica en /cmd_vel → el robot se mueve
```

---

## 🛠️ Tecnologías Utilizadas

| Tecnología | Versión | Rol |
|---|---|---|
| ROS2 Humble | Humble Hawksbill | Framework de robótica y comunicación entre nodos |
| Gazebo Classic | 11.x | Entorno de simulación 3D |
| TurtleBot3 Waffle | — | Robot simulado con cámara RGB integrada |
| Python | 3.10 | Lenguaje principal del agente |
| google-genai SDK | Latest | Cliente oficial para la API de Gemini |
| Gemini Robotics ER | 1.6-preview | Modelo VLA para razonamiento espacial |
| OpenCV (cv2) | 4.x | Captura y guardado de imágenes |
| cv_bridge | ROS2 | Conversión entre mensajes ROS2 e imágenes OpenCV |
| Ubuntu | 22.04 LTS | Sistema operativo requerido para ROS2 Humble |

---

## ✅ Prerrequisitos

- Ubuntu 22.04 LTS
- ROS2 Humble instalado ([documentación oficial](https://docs.ros.org/en/humble/Installation.html))
- API Key de Gemini desde [aistudio.google.com](https://aistudio.google.com)

---

## 📦 Instalación

### 1. Instalar TurtleBot3 y Gazebo

```bash
sudo apt update
sudo apt install -y ros-humble-turtlebot3* ros-humble-gazebo-ros-pkgs
```

### 2. Agregar variables de entorno al ~/.bashrc

```bash
echo "export TURTLEBOT3_MODEL=waffle" >> ~/.bashrc
echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc
source ~/.bashrc
```

### 3. Instalar dependencias de Python

```bash
pip install google-genai opencv-python
pip install "numpy<2" --force-reinstall
```

> ⚠️ NumPy 2.x es incompatible con cv_bridge de ROS2 Humble. El downgrade es obligatorio.

### 4. Clonar el repositorio

```bash
git clone https://github.com/imjuanpax/vla-ros2-gazebo-gemini.git
cd vla-ros2-gazebo-gemini
```

### 5. Configurar la API Key

```bash
cp .env.example .env
```

Edita el archivo `.env` y agrega tu API Key:

```
GEMINI_API_KEY=tu_api_key_aqui
```

### 6. Crear la carpeta de capturas

```bash
mkdir -p captures
```

---

## 🚀 Cómo Ejecutar

Necesitas **3 terminales** abiertas simultáneamente.

### Terminal 1 — Lanzar Gazebo

```bash
source /opt/ros/humble/setup.bash
export TURTLEBOT3_MODEL=waffle
ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py
```

Espera a que abra la ventana de Gazebo y el robot sea visible en el entorno.

### Terminal 2 — Verificar la cámara

```bash
source /opt/ros/humble/setup.bash
ros2 topic list | grep camera
```

Debe aparecer `/camera/image_raw`. Si no aparece, Gazebo no está corriendo correctamente.

### Terminal 3 — Correr el Agente VLA

```bash
source /opt/ros/humble/setup.bash
python3 vla_agent_node.py
```

Cuando aparezca `VLA Agent listo.`, escribe tu instrucción y presiona Enter:

```
[VLA] Escribe instrucción para el robot (Enter para ejecutar):
> gira a la izquierda y avanza
```

---

## 📁 Estructura del Proyecto

```
vla-ros2-gazebo-gemini/
├── vla_agent_node.py    # Nodo principal del agente VLA
├── captures/            # Imágenes capturadas por el robot (ignoradas por git)
│   └── .gitkeep
├── .env.example         # Plantilla de variables de entorno
├── .gitignore
└── README.md
```

---

## ⚙️ Cómo Funciona

1. El agente se suscribe a `/camera/image_raw` y almacena el frame más reciente.
2. Cuando el usuario escribe una instrucción, el frame actual se guarda en `captures/` con timestamp.
3. La imagen y la instrucción se envían a **Gemini Robotics ER 1.6** mediante el SDK `google-genai`.
4. Gemini responde con un JSON:
   ```json
   {"action": "forward", "duration": 2.0, "reason": "camino despejado al frente"}
   ```
5. El nodo publica un mensaje `Twist` en `/cmd_vel` durante la duración indicada y luego detiene el robot.

---

## 🔧 Solución de Problemas

| Error | Causa | Solución |
|---|---|---|
| `AttributeError: _ARRAY_API not found` | NumPy 2.x incompatible con cv_bridge | `pip install "numpy<2" --force-reinstall` |
| `429 RESOURCE_EXHAUSTED` | Límite de cuota del free tier de Gemini | Esperar ~60 segundos e intentar de nuevo |
| `404 NOT_FOUND` | Nombre del modelo no disponible para tu key | Listar modelos con `python3 -c "from google import genai; c = genai.Client(api_key='KEY'); [print(m.name) for m in c.models.list()]"` |
| `/camera/image_raw` no aparece | Gazebo no está corriendo o modelo incorrecto | Verificar que `TURTLEBOT3_MODEL=waffle` esté exportado |

---

## 📄 Licencia

MIT License — libre de usar, modificar y distribuir.

---

## 🙌 Créditos

- [ROS2 Humble](https://docs.ros.org/en/humble/)
- [TurtleBot3](https://emanual.robotis.com/docs/en/platform/turtlebot3/overview/)
- [Google Gemini API](https://ai.google.dev/)
- [Gemini Robotics](https://deepmind.google/technologies/gemini-robotics/)
