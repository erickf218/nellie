"""
Punto de entrada de la demo de firmware del robot Vanes.

Ejecuta una ruta de prueba (negocio -> Punto Vanes) usando navegación por
tiempo con evasión básica de obstáculos. Funciona tanto en una Raspberry Pi
real conectada al hardware, como en una computadora normal en modo
simulado (para probar/depurar la lógica de navegación sin robot físico).
"""
import logging

import config
from hardware.motors import DriveSystem
from hardware.ultrasonic import ObstacleSensor
from navigation.state_machine import Navigator, RobotState

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)


def on_state_change(state: RobotState, detail: str) -> None:
    """
    Placeholder para la futura integración con el backend (WebSocket/MQTT).
    Por ahora solo imprime el cambio de estado en consola: cuando
    construyamos el backend, aquí es donde se enviará la actualización
    en tiempo real al alumno y al negocio.
    """
    print(f"[ROBOT -> BACKEND] estado={state.name} detalle='{detail}'")


def main() -> None:
    drive = DriveSystem(
        left_forward_pin=config.LEFT_FORWARD_PIN,
        left_backward_pin=config.LEFT_BACKWARD_PIN,
        left_enable_pin=config.LEFT_ENABLE_PIN,
        right_forward_pin=config.RIGHT_FORWARD_PIN,
        right_backward_pin=config.RIGHT_BACKWARD_PIN,
        right_enable_pin=config.RIGHT_ENABLE_PIN,
    )
    sensor = ObstacleSensor(
        trigger_pin=config.FRONT_TRIGGER_PIN,
        echo_pin=config.FRONT_ECHO_PIN,
    )

    navigator = Navigator(
        drive=drive,
        sensor=sensor,
        waypoints=config.WAYPOINTS,
        on_state_change=on_state_change,
    )

    success = navigator.run()
    if success:
        print("Robot llegó al Punto Vanes.")
    else:
        print("Robot bloqueado, requiere intervención.")


if __name__ == "__main__":
    main()
