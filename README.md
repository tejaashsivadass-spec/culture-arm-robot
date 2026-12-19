# CultureArm

A 4-DOF robotic drawing arm that **sees a shape, recognises it and draws it with a pen**. A webcam captures a shape, OpenCV extracts its outline, the program classifies it (for example a triangle), shows you the robot coordinates it will use, and, once you confirm, the Arduino-controlled arm draws it on paper.

Built for the **World Robot Olympiad (WRO)**.

<!-- Add a photo or GIF of the arm drawing here, e.g. ![CultureArm drawing](docs/culture-arm.gif) -->

---

## Table of contents

- [How it works](#how-it-works)
- [Features](#features)
- [Hardware](#hardware)
- [Repository structure](#repository-structure)
- [Getting started](#getting-started)
- [Serial protocol](#serial-protocol)
- [Calibration](#calibration)
- [Lessons learned](#lessons-learned)
- [Known issues](#known-issues)
- [Roadmap](#roadmap)
- [License](#license)

---

## How it works

```
Webcam -> contour detection -> shape classification
      -> predefined calibrated coordinates -> plot + printout
      -> Y/N confirmation -> shape command over USB serial
      -> Arduino UNO -> PCA9685 -> servos -> pen on paper
```

`draw.py` runs six stages:

1. **Capture:** the webcam takes a picture of the shape.
2. **Detect:** OpenCV finds the shape's contour in the image.
3. **Classify:** the contour is classified into one of the known shapes. If it matches none, the program stops with an error instead of drawing something wrong.
4. **Load coordinates:** the shape's predefined, calibrated robot coordinates (base, shoulder, elbow, wrist angles) are looked up.
5. **Preview:** a plot shows the detected contour and the robot coordinates, and the coordinates are printed in the terminal.
6. **Confirm and draw:** the program asks `Execute drawing? (Y/N)`. Only on `Y` does it connect to the Arduino and send the shape's name as a single serial command (for example `TRIANGLE`). The firmware draws the shape from its own calibrated coordinates.

The Python side introduces **no inverse kinematics and no new coordinates**. The vision stage decides *which* shape to draw, and the firmware's tested, unmodified coordinates decide *how* it is drawn. This keeps the robot's motion repeatable and safe.

## Features

- End-to-end pipeline from camera to drawing
- Shape recognition, so the arm draws a clean, calibrated version of what it sees
- Preview plot and printed coordinates before anything moves
- Explicit Y/N confirmation before the robot executes
- Safe abort if the shape cannot be classified
- Single-command drawing: one shape name triggers the whole drawing
- Modular Arduino firmware (config, servo control, motion planning, pen control, serial protocol)
- Parametric OpenSCAD files for the arm structure
- Timestamped logging of every pipeline stage

## Hardware

| Part | Purpose |
|---|---|
| Arduino UNO | Main controller (USB serial to the PC) |
| PCA9685 16-channel servo driver | Drives the servos over I2C (default address `0x40`) |
| RDS3115MG servos | Main joints (base, shoulder, elbow, wrist) |
| MG90S micro servo | Pen lift |
| 3D-printed parts and metal brackets | Arm structure |
| Spring-compliant pen holder | Keeps the pen in light, even contact with the paper |
| USB webcam | Shape capture |
| External servo power supply | Powers the servos separately from the Arduino |

> Add your power supply rating, wiring table and pin connections here, for example PCA9685 to Arduino (`SDA`, `SCL`, `5V`, `GND`) and the channel assigned to each servo.

**Budget:** the arm was designed to a budget of about ₹11,000 INR, using parts from Indian suppliers such as Robu.in and Robocraze.

## Repository structure

> Adjust the firmware and cad folders to match your repo.

```
CultureArm/
├── draw.py                  # Entry point: runs the full pipeline
├── culture_arm_draw/        # Python package
│   ├── vision.py            # Image capture and contour detection
│   ├── classify.py          # Contour -> shape name
│   ├── coordinates.py       # Predefined calibrated coordinates per shape
│   ├── visualize.py         # Plot of the contour and robot coordinates
│   └── serial_comm.py       # Arduino connection and shape commands
├── firmware/                # Arduino sketch
│   ├── Config.h             # Servo limits, pen angles, shape coordinates
│   ├── ServoController.h/.cpp  # PCA9685 wrapper: begin(), setAngle(channel, degrees)
│   ├── MotionPlanner
│   ├── PenController
│   └── SerialProtocol
├── cad/                     # OpenSCAD source and exported STL files
├── docs/                    # Photos, wiring diagram, notes
├── .gitignore
├── LICENSE
└── README.md
```

## Getting started

### Requirements

- Python 3.10
- Arduino IDE with the **Adafruit PWM Servo Driver Library** (`Adafruit_PWMServoDriver`)
- Python packages: `opencv-python`, `numpy`, `pyserial`, `matplotlib` *(for the preview plot; adjust to what `visualize.py` uses)*

### 1. Flash the firmware

1. Open the sketch in `firmware/` in the Arduino IDE.
2. Install the Adafruit PWM Servo Driver Library from the Library Manager.
3. Check the values in `Config.h` (servo limits, pen-up and pen-down angles, shape coordinates).
4. Select your board and port, then upload.

### 2. Set up Python

```bash
pip install opencv-python numpy pyserial matplotlib
```

If you have several Python versions installed, install and run with the same one, for example `py -3.10 -m pip install ...` and `py -3.10 draw.py`.

### 3. Run

1. Connect the Arduino by USB and power the servos from the external supply.
2. Set the serial port (for example `COM3` or `/dev/ttyUSB0`) in `culture_arm_draw/serial_comm.py`.
3. Close the Arduino Serial Monitor so it does not hold the port.
4. Open a terminal in the folder that contains `draw.py` and run:

```bash
python draw.py
```

5. A camera window opens (camera 0). Place the shape in view and press **SPACE** to capture, or **ESC** to cancel. Cancelling prints `Capture cancelled by user.` and exits cleanly; it is not an error.
6. Check the plot and the printed coordinates, then type `Y` to draw or `N` to cancel.

`draw.py` does not run the C++ code itself. The firmware is compiled and uploaded to the Arduino once from the Arduino IDE, and from then on `draw.py` talks to it over USB serial.

## Firmware notes

`ServoController` is a thin wrapper around the PCA9685. The rest of the firmware works in **degrees and channel numbers**, never raw PWM pulses:

```cpp
ServoController servos;
servos.begin();
servos.setAngle(channel, angleDeg);   // e.g. servos.setAngle(0, 90.0);
```

Servo limits and pen angles live in `Config.h`.

## Serial protocol

Text commands at **115200 baud**, one per line. The firmware replies `OK` or `ERR`, and the PC waits for that reply before continuing.

| Command | Description |
|---|---|
| `<SHAPE>` (for example `TRIANGLE`) | Draw that shape from the firmware's calibrated coordinates |
| `HOME` | Move to the home position |
| `PENUP` / `PENDOWN` | Lift or lower the pen |
| `MOVEJ b s e w` | Move to joint angles: base, shoulder, elbow, wrist (degrees) |

> Replace the shape names with the full list your firmware supports, and remove any command above that your current firmware no longer accepts.

## Calibration

Each shape's coordinates are calibrated on the physical arm and stored in the firmware (and mirrored in `coordinates.py` for the preview). They should not be edited casually. To recalibrate:

1. Command each joint position by hand and check where the pen lands on the paper.
2. Adjust the values until the drawn shape is correct, then update `Config.h` and `coordinates.py` together so the preview matches what the robot does.
3. Check each servo's direction by testing; the pen-up and pen-down angles in particular can end up swapped.

## Lessons learned

- **Calibrated coordinates beat live maths.** Using predefined, tested coordinates for each shape made drawing repeatable, after earlier inverse-kinematics experiments ran into link-length and wrist-geometry mismatches.
- **Handshake the serial link.** Read until `OK`/`ERR` before sending the next command, or the Arduino's 64-byte buffer overflows.
- **Measure, don't assume.** Differences between the CAD values and the built arm cause systematic positioning errors.
- **Test servo directions.** Pen-up and pen-down angles were found swapped only by physical testing.
- **Keep Python versions consistent.** A `ModuleNotFoundError` for `serial` came from installing packages into a different Python version than the one running the script.
- **Moving from WiFi/ESP32 to USB serial** with the Arduino UNO made communication much simpler.

## Known issues

- Serial output can be corrupted if two programs open the same COM port (for example the Serial Monitor and the Python script) or the baud rates do not match.
- Shapes are only recognised if they are clearly visible, well lit and reasonably centred in the camera view.

> Remove any item above you have already fixed, and add any shapes that classify unreliably.

## Roadmap

- [ ] Add more shapes
- [ ] Add photos, a wiring diagram and a demo video
- [ ] Support drawing arbitrary shapes from the detected contour

## License

Released under the [MIT License](LICENSE). *(Change this if you chose a different license.)*

## Author

Built by **Shazam (S. Tejaash)**, Robotics Engineer.
