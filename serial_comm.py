import logging
import time

import serial

logger = logging.getLogger(__name__)

SERIAL_PORT = "COM3"
BAUD_RATE = 115200
RESPONSE_TIMEOUT_S = 5.0


def connect(port=SERIAL_PORT, baud=BAUD_RATE, timeout=1):
    logger.info("Connecting to Arduino on %s @ %d ...", port, baud)
    ser = serial.Serial(port, baud, timeout=timeout)
    time.sleep(2)  # let the board finish its reset-on-connect

    while ser.in_waiting:
        logger.info("Arduino: %s", ser.readline().decode(errors="replace").strip())

    logger.info("Connected.")
    return ser


def send_shape_command(ser, shape_name, response_timeout=RESPONSE_TIMEOUT_S):
    cmd = f"{shape_name}\n"
    logger.info("Sending command: %s", shape_name)
    ser.write(cmd.encode())
    ser.flush()

    deadline = time.time() + response_timeout
    while time.time() < deadline:
        if ser.in_waiting:
            line = ser.readline().decode(errors="replace").strip()
            if not line:
                continue
            logger.info("Arduino: %s", line)
            if line.startswith("OK"):
                return True
            if line.startswith("ERR"):
                logger.error("Arduino reported error: %s", line)
                return False
        time.sleep(0.05)

    logger.warning("No completion response from Arduino within %.1fs.", response_timeout)
    return False
