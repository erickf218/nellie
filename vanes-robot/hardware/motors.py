"""
Control diferencial de motores DC vía driver L298N usando gpiozero.

Funciona tanto en una Raspberry Pi real como en modo simulación (sin
hardware conectado), para poder probar la lógica de navegación en
cualquier computadora antes de subirla al robot.
"""
from __future__ import annotations
import logging

logger = logging.getLogger("vanes.motors")


def _running_on_pi() -> bool:
    try:
        with open("/proc/cpuinfo") as f:
            content = f.read()
            return "Raspberry Pi" in content or "BCM" in content
    except FileNotFoundError:
        return False


try:
    from gpiozero import Motor, Device
    from gpiozero.pins.mock import MockFactory, MockPWMPin

    if not _running_on_pi():
        # pin_class=MockPWMPin es necesario porque Motor usa PWM (enable=True)
        Device.pin_factory = MockFactory(pin_class=MockPWMPin)
        logger.warning(
            "No se detectó una Raspberry Pi real: usando pines simulados (MockFactory)."
        )

    GPIOZERO_AVAILABLE = True
except ImportError:
    GPIOZERO_AVAILABLE = False
    logger.warning("gpiozero no está instalado; DriveSystem correrá en modo simulación pura.")


class DriveSystem:
    """Controla dos motores DC (izquierdo/derecho) para dar tracción diferencial."""

    def __init__(
        self,
        left_forward_pin: int,
        left_backward_pin: int,
        left_enable_pin: int,
        right_forward_pin: int,
        right_backward_pin: int,
        right_enable_pin: int,
    ) -> None:
        self._simulated = not GPIOZERO_AVAILABLE
        if GPIOZERO_AVAILABLE:
            self.left_motor = Motor(
                forward=left_forward_pin,
                backward=left_backward_pin,
                enable=left_enable_pin,
                pwm=True,
            )
            self.right_motor = Motor(
                forward=right_forward_pin,
                backward=right_backward_pin,
                enable=right_enable_pin,
                pwm=True,
            )
        else:
            self.left_motor = None
            self.right_motor = None

    def _apply(self, left_speed: float, right_speed: float) -> None:
        """left_speed/right_speed en [-1.0, 1.0]. Negativo = reversa."""
        left_speed = max(-1.0, min(1.0, left_speed))
        right_speed = max(-1.0, min(1.0, right_speed))

        if self._simulated:
            logger.debug(f"[SIM] motores -> izq={left_speed:.2f} der={right_speed:.2f}")
            return

        for motor, speed in ((self.left_motor, left_speed), (self.right_motor, right_speed)):
            if speed > 0:
                motor.forward(speed)
            elif speed < 0:
                motor.backward(abs(speed))
            else:
                motor.stop()

    def forward(self, speed: float) -> None:
        self._apply(speed, speed)

    def backward(self, speed: float) -> None:
        self._apply(-speed, -speed)

    def turn_left(self, speed: float) -> None:
        self._apply(-speed, speed)

    def turn_right(self, speed: float) -> None:
        self._apply(speed, -speed)

    def stop(self) -> None:
        self._apply(0.0, 0.0)
