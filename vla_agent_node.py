import os
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from geometry_msgs.msg import Twist
from cv_bridge import CvBridge
import cv2, json, time, threading
from google import genai
from google.genai import types

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

class VLAAgentNode(Node):
    def __init__(self):
        super().__init__('vla_agent_node')
        self.bridge = CvBridge()
        self.latest_image = None
        self.user_goal = "muévete hacia el área más despejada visible"
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.create_subscription(Image, '/camera/image_raw', self.image_cb, 10)

        self.client = genai.Client(api_key=GEMINI_API_KEY)
        self.get_logger().info("VLA Agent listo.")
        self.get_logger().info(f"Instrucción actual: '{self.user_goal}'")

        # Hilo separado para leer instrucciones del usuario
        self.input_thread = threading.Thread(target=self.read_user_input, daemon=True)
        self.input_thread.start()

    def read_user_input(self):
        while True:
            try:
                new_goal = input("\n[VLA] Escribe instrucción para el robot (Enter para ejecutar):\n> ").strip()
                if new_goal:
                    self.user_goal = new_goal
                    self.get_logger().info(f"Nueva instrucción: '{self.user_goal}'")
                    self.analyze_and_move()
            except EOFError:
                break

    def image_cb(self, msg):
        self.latest_image = self.bridge.imgmsg_to_cv2(msg, 'bgr8')

    def analyze_and_move(self):
        if self.latest_image is None:
            self.get_logger().warn("Sin imagen aún, espera a que Gazebo envíe frames...")
            return

        try:
            cv2.imwrite(f'/home/imjuanpax/MP3/captures/robot_{int(time.time())}.jpg', self.latest_image)
            cv2.imwrite('/tmp/robot_view.jpg', self.latest_image)
            with open('/tmp/robot_view.jpg', 'rb') as f:
                img_bytes = f.read()

            prompt = f"""
            Eres el sistema de control de un robot TurtleBot3 en Gazebo.
            El usuario quiere que el robot: "{self.user_goal}"

            Analiza la imagen de la cámara del robot y decide la acción más adecuada
            para cumplir la instrucción del usuario.

            Responde SOLO con un JSON válido con este formato exacto, sin texto adicional:
            {{"action": "forward", "duration": 2.0, "reason": "explicación breve"}}

            Valores válidos para action: forward, backward, left, right, stop
            Ajusta duration entre 1.0 y 5.0 segundos según la distancia estimada.
            """

            self.get_logger().info("Enviando imagen a Gemini Robotics...")

            response = self.client.models.generate_content(
                model='gemini-robotics-er-1.6-preview',
                contents=[
                    types.Part.from_bytes(data=img_bytes, mime_type='image/jpeg'),
                    types.Part.from_text(text=prompt)
                ]
            )

            raw = response.text.strip().replace('```json', '').replace('```', '').strip()

            try:
                result = json.loads(raw)
                self.get_logger().info(f"Gemini dice: {result}")
                self.execute_action(result)
            except json.JSONDecodeError as e:
                self.get_logger().error(f"Error parseando JSON: {e} | Raw: {raw}")

        except Exception as e:
            if '429' in str(e):
                self.get_logger().warn("Rate limit alcanzado, espera unos segundos e intenta de nuevo...")
            else:
                self.get_logger().error(f"Error llamando a Gemini: {e}")

    def execute_action(self, result):
        twist = Twist()
        action = result.get("action", "stop")

        if action == "forward":    twist.linear.x = 0.2
        elif action == "backward": twist.linear.x = -0.2
        elif action == "left":     twist.angular.z = 0.5
        elif action == "right":    twist.angular.z = -0.5

        duration = result.get("duration", 2.0)
        reason = result.get("reason", "")
        self.get_logger().info(f"Ejecutando: {action} por {duration}s — {reason}")

        end = time.time() + duration
        while time.time() < end:
            self.cmd_pub.publish(twist)
            time.sleep(0.1)

        self.cmd_pub.publish(Twist())
        self.get_logger().info("Movimiento completado. Escribe otra instrucción cuando quieras.")

def main():
    rclpy.init()
    node = VLAAgentNode()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()