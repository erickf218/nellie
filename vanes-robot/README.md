# Vanes — Firmware del robot (demo)

Base de código para la demo de navegación autónoma del robot Vanes,
usando materiales baratos: Raspberry Pi + driver de motores L298N +
sensor ultrasónico HC-SR04.

## Qué valida esta demo

- Navegación autónoma entre puntos fijos (dead reckoning por tiempo).
- Lógica de "semáforo" de tráfico: pasillo despejado / gente / congestión
  extrema, con prioridad seguridad > precisión > velocidad.
- Estructura de estados (`IDLE`, `NAVIGATING`, `SLOWING`, `WAITING`,
  `ARRIVED`, `BLOCKED`) lista para conectarse después a un backend en
  tiempo real (WebSocket/MQTT) — ver el callback `on_state_change` en
  `main.py`.

Todavía **no** incluye: SLAM/mapa real, localización precisa (encoders/IMU),
comunicación con backend, ni control de la cerradura del compartimento.
Esos son los siguientes pilares a construir.

## Estructura

```
vanes-robot/
├── config.py                  # pines, velocidades, umbrales, ruta (waypoints)
├── main.py                    # punto de entrada de la demo
├── hardware/
│   ├── motors.py               # tracción diferencial (L298N)
│   └── ultrasonic.py           # sensor de distancia (HC-SR04)
└── navigation/
    └── state_machine.py        # máquina de estados + lógica de semáforo
```

## Instalación (en la Raspberry Pi)

```bash
pip install gpiozero RPi.GPIO --break-system-packages
python3 main.py
```

## Modo simulado (probar sin robot físico)

El código detecta automáticamente si está corriendo en una Raspberry Pi
real (revisando `/proc/cpuinfo`). Si no la detecta, usa motores y sensor
simulados, para que puedas probar/ajustar la lógica de navegación en
cualquier laptop antes de subirla al robot:

```bash
pip install gpiozero
python3 main.py
```

Verás en consola los cambios de estado del robot y cómo reacciona a
obstáculos simulados (aleatorios).

## Cableado sugerido (L298N)

| Señal L298N | Pin Raspberry Pi (BCM) |
|---|---|
| IN1 (motor izq. adelante) | GPIO17 |
| IN2 (motor izq. atrás) | GPIO27 |
| ENA (PWM motor izq.) | GPIO18 |
| IN3 (motor der. adelante) | GPIO22 |
| IN4 (motor der. atrás) | GPIO23 |
| ENB (PWM motor der.) | GPIO13 |

## Cableado sugerido (HC-SR04 frontal)

| Señal | Pin Raspberry Pi (BCM) |
|---|---|
| Trigger | GPIO5 |
| Echo (con divisor de voltaje 5V→3.3V) | GPIO6 |

**Importante:** el pin Echo del HC-SR04 da 5V y la Raspberry Pi solo
acepta 3.3V en sus GPIO. Usa un divisor de voltaje (dos resistencias,
p. ej. 1kΩ y 2kΩ) entre Echo y el GPIO para no dañar la Pi.

## Ajustar la ruta de la demo

Edita `WAYPOINTS` en `config.py`. Cada waypoint define un giro opcional
y cuántos segundos avanzar en línea recta. Ajusta los tiempos según la
velocidad real de tus motores y la distancia real del recorrido.

## Siguientes pilares (en orden sugerido)

1. **Cerradura del compartimento** — servo motor + comando remoto simulado.
2. **Comunicación robot ↔ backend** — WebSocket o MQTT, reemplazando el
   `print()` de `on_state_change` en `main.py`.
3. **Localización mejorada** — encoders en las ruedas para navegación por
   distancia real en vez de por tiempo.
4. **Mapa de waypoints editable** — mover `WAYPOINTS` a una base de datos
   o archivo JSON para no tener que hardcodear rutas nuevas en el código.
