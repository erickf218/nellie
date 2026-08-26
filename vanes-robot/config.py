"""
Configuración central del robot Vanes.
Ajusta estos valores según tu cableado real del L298N y los sensores HC-SR04.
"""

# --- Pines del driver de motores (L298N) ---
# Motor izquierdo
LEFT_FORWARD_PIN = 17
LEFT_BACKWARD_PIN = 27
LEFT_ENABLE_PIN = 18  # PWM

# Motor derecho
RIGHT_FORWARD_PIN = 22
RIGHT_BACKWARD_PIN = 23
RIGHT_ENABLE_PIN = 13  # PWM

# --- Pines del sensor ultrasónico frontal (HC-SR04) ---
FRONT_TRIGGER_PIN = 5
FRONT_ECHO_PIN = 6

# --- Velocidades (0.0 a 1.0, porcentaje de PWM) ---
SPEED_NORMAL = 0.6
SPEED_SLOW = 0.3
SPEED_TURN = 0.5

# --- Umbrales de distancia (metros) para el semáforo de obstáculos ---
# > SAFE_DISTANCE_M      -> verde: pasillo despejado, velocidad normal
# SLOW_DISTANCE_M..SAFE  -> amarillo: hay gente, reduce velocidad
# < STOP_DISTANCE_M      -> rojo: congestión extrema, se detiene
SAFE_DISTANCE_M = 1.2
SLOW_DISTANCE_M = 0.6
STOP_DISTANCE_M = 0.3

# Tiempo máximo (segundos) esperando antes de reportar bloqueo total
MAX_WAIT_SECONDS = 15

# --- Ruta de la demo (waypoints) ---
# Navegación por tiempo (dead reckoning): suficiente para una demo con
# materiales baratos, sin necesidad de encoders ni IMU todavía.
# Cada waypoint = giro opcional + cuánto avanzar en línea recta.
WAYPOINTS = [
    {"name": "Salida del negocio", "turn": None, "forward_seconds": 3.0},
    {"name": "Pasillo principal", "turn": None, "forward_seconds": 5.0},
    {"name": "Punto Vanes - Edificio 7", "turn": "right", "forward_seconds": 2.0},
]

TURN_DURATION_SECONDS = 0.8  # cuánto tiempo gira el robot para un giro de ~90°
