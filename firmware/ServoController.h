#ifndef SERVO_CONTROLLER_H
#define SERVO_CONTROLLER_H

#include <Adafruit_PWMServoDriver.h>

// Thin wrapper around the PCA9685 -- everything else in the codebase
// talks in degrees and channel numbers, never in raw PWM pulses.
class ServoController {
  public:
    void begin();
    void setAngle(uint8_t channel, float angleDeg);

  private:
    Adafruit_PWMServoDriver pwm = Adafruit_PWMServoDriver(0x40);
};

#endif
