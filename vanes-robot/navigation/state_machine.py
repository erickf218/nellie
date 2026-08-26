"""
Máquina de estados de navegación del robot Vanes.

Implementa la lógica de "semáforo" descrita en el proyecto:
  verde  -> pasillo despejado, velocidad normal
  amarillo -> mucha gente, reduce velocidad
  rojo   -> congestión extrema, espera o aborta

Prioridad: seguridad > precisión > velocidad.
"""
from __future__ import annotations
import logging
import time
from enum import Enum, auto
from typing import Callable, Optional

from hardware.motors import DriveSystem
from hardware.ultrasonic import ObstacleSensor
import config

logger = logging.getLogger("vanes.navigation")


class RobotState(Enum):
    IDLE = auto()
    NAVIGATING = auto()
    SLOWING = auto()
    WAITING = auto()
    ARRIVED = auto()
    BLOCKED = auto()
    ERROR = auto()


class TrafficLevel(Enum):
    CLEAR = auto()      # verde
    MODERATE = auto()   # amarillo
    CONGESTED = auto()  # rojo


def classify_traffic(distance_m: float) -> TrafficLevel:
    if distance_m >= config.SAFE_DISTANCE_M:
        return TrafficLevel.CLEAR
    if distance_m >= config.SLOW_DISTANCE_M:
        return TrafficLevel.MODERATE
    return TrafficLevel.CONGESTED


class Navigator:
    """
    Ejecuta una ruta compuesta por waypoints (giro opcional + avance por
    tiempo), monitoreando obstáculos en todo momento y ajustando velocidad
    o deteniéndose según el nivel de tráfico detectado.
    """

    def __init__(
        self,
        drive: DriveSystem,
        sensor: ObstacleSensor,
        waypoints: list[dict],
        on_state_change: Optional[Callable[[RobotState, str], None]] = None,
        poll_interval_s: float = 0.15,
    ) -> None:
        self.drive = drive
        self.sensor = sensor
        self.waypoints = waypoints
        self.state = RobotState.IDLE
        self._on_state_change = on_state_change
        self._poll_interval_s = poll_interval_s

    def _set_state(self, state: RobotState, detail: str = "") -> None:
        self.state = state
        logger.info(f"Estado -> {state.name} {('(' + detail + ')') if detail else ''}")
        if self._on_state_change:
            self._on_state_change(state, detail)

    def _turn(self, direction: str) -> None:
        self._set_state(self.state, f"girando {direction}")
        if direction == "left":
            self.drive.turn_left(config.SPEED_TURN)
        elif direction == "right":
            self.drive.turn_right(config.SPEED_TURN)
        time.sleep(config.TURN_DURATION_SECONDS)
        self.drive.stop()

    def _advance_segment(self, duration_s: float, waypoint_name: str) -> bool:
        """
        Avanza durante duration_s segundos "efectivos", ajustando velocidad
        según obstáculos. Devuelve False si el segmento se abortó por
        bloqueo prolongado (semáforo rojo por más de MAX_WAIT_SECONDS).
        """
        elapsed = 0.0
        waited = 0.0
        while elapsed < duration_s:
            distance = self.sensor.distance_m
            traffic = classify_traffic(distance)

            if traffic == TrafficLevel.CLEAR:
                self._set_state(RobotState.NAVIGATING, waypoint_name)
                self.drive.forward(config.SPEED_NORMAL)
                waited = 0.0
                elapsed += self._poll_interval_s

            elif traffic == TrafficLevel.MODERATE:
                self._set_state(
                    RobotState.SLOWING, f"{waypoint_name} - obstáculo a {distance}m"
                )
                self.drive.forward(config.SPEED_SLOW)
                waited = 0.0
                elapsed += self._poll_interval_s

            else:  # CONGESTED
                self.drive.stop()
                self._set_state(
                    RobotState.WAITING, f"{waypoint_name} - obstáculo a {distance}m"
                )
                waited += self._poll_interval_s
                if waited >= config.MAX_WAIT_SECONDS:
                    self._set_state(RobotState.BLOCKED, waypoint_name)
                    return False
                # mientras espera, no avanza el progreso del segmento

            time.sleep(self._poll_interval_s)

        self.drive.stop()
        return True

    def run(self) -> bool:
        """Ejecuta todos los waypoints en orden. Devuelve True si llegó bien."""
        self._set_state(RobotState.NAVIGATING, "iniciando ruta")
        for wp in self.waypoints:
            if wp.get("turn"):
                self._turn(wp["turn"])
            ok = self._advance_segment(wp["forward_seconds"], wp["name"])
            if not ok:
                logger.error(f"Ruta abortada en: {wp['name']}")
                self.drive.stop()
                return False

        self._set_state(RobotState.ARRIVED, "destino alcanzado")
        self.drive.stop()
        return True
