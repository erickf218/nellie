"""
Sensor ultrasónico HC-SR04 vía gpiozero, con modo simulado para pruebas
sin hardware conectado.
"""
from __future__ import annotations
import logging
import random

logger = logging.getLogger("vanes.ultrasonic")

def _running_on_pi() -> bool:
    try:
        with open("/proc/cpuinfo") as f:
            content = f.read()
            return "Raspberry Pi" in content or "BCM" in content
    except FileNotFoundError:
        return False


try:
    from gpiozero import DistanceSensor

    GPIOZERO_AVAILABLE = True
except ImportError:
    GPIOZERO_AVAILABLE = False


class ObstacleSensor:
    """Reporta la distancia (en metros) al obstáculo más cercano al frente del robot."""

    def __init__(self, trigger_pin: int, echo_pin: int, max_distance: float = 2.0) -> None:
        # Solo usamos el hardware real de gpiozero si de verdad estamos en
        # una Raspberry Pi. Fuera de una Pi, usamos un simulador propio y
        # rápido en vez de la simulación de eco de gpiozero (que respeta
        # tiempos de timeout reales y hace la demo muy lenta de probar).
        self._simulated = not (GPIOZERO_AVAILABLE and _running_on_pi())
        self._max_distance = max_distance
        if not self._simulated:
            self._sensor = DistanceSensor(
                trigger=trigger_pin, echo=echo_pin, max_distance=max_distance
            )
        else:
            self._sensor = None
            logger.warning(
                "No se detectó una Raspberry Pi real: usando lecturas de distancia simuladas."
            )
        # Estado interno usado solo en modo simulado (arranca "despejado")
        self._sim_distance = max_distance

    @property
    def distance_m(self) -> float:
        if self._simulated:
            # Genera una lectura con algo de ruido para poder probar la
            # lógica de navegación sin hardware real conectado.
            self._sim_distance = max(
                0.05, min(self._max_distance, self._sim_distance + random.uniform(-0.15, 0.15))
            )
            return round(self._sim_distance, 2)
        return round(self._sensor.distance, 2)

    def simulate_obstacle(self, distance_m: float) -> None:
        """Solo para pruebas: fuerza una lectura simulada específica."""
        if self._simulated:
            self._sim_distance = distance_m
