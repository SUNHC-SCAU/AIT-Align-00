/*
 * AIT-Align pan-tilt/trigger controller (ESP32-S3, Arduino framework).
 *
 * This is source-level design for the v0.1 bench rig.
 * Keep the e-stop circuit in hardware; firmware is not a safety device.
 */

#include <AccelStepper.h>
#include <Adafruit_BNO08x.h>
#include <ArduinoJson.h>
#include <Wire.h>

// ---- pin map (verify against the carrier/perfboard before power-up) ----
static constexpr int PIN_YAW_STEP = 4;
static constexpr int PIN_YAW_DIR = 5;
static constexpr int PIN_YAW_EN = 6;
static constexpr int PIN_TILT_STEP = 7;
static constexpr int PIN_TILT_DIR = 15;
static constexpr int PIN_TILT_EN = 16;
static constexpr int PIN_YAW_LIMIT = 17;
static constexpr int PIN_TILT_LIMIT = 18;
static constexpr int PIN_ESTOP = 8;       // active-low mushroom button
static constexpr int PIN_TRIGGER = 9;
static constexpr int PIN_LED = 10;
static constexpr int PIN_I2C_SDA = 1;     // explicit to avoid default-pin conflict
static constexpr int PIN_I2C_SCL = 2;

static constexpr float STEPS_PER_DEG = 200.0f * 16.0f / 360.0f;  // 1/16 microstepping
static constexpr float PAN_LIMIT_DEG = 45.0f;
static constexpr float TILT_LIMIT_DEG = 30.0f;
static constexpr float MAX_SPEED = 600.0f; // steps/s, software limit

AccelStepper yaw(AccelStepper::DRIVER, PIN_YAW_STEP, PIN_YAW_DIR);
AccelStepper tilt(AccelStepper::DRIVER, PIN_TILT_STEP, PIN_TILT_DIR);
Adafruit_BNO08x bno(-1);
bool imu_ok = false;
bool homed = false;
bool estop_latched = false;
int led_pwm = 0;
float imu_quat[4] = {1.0f, 0.0f, 0.0f, 0.0f};

void set_motor_enabled(bool enabled) {
  digitalWrite(PIN_YAW_EN, enabled ? LOW : HIGH);
  digitalWrite(PIN_TILT_EN, enabled ? LOW : HIGH);
}

bool estop_active() {
  return digitalRead(PIN_ESTOP) == LOW;
}

void send_status() {
  JsonDocument doc;
  doc["ok"] = true;
  doc["pan_deg"] = yaw.currentPosition() / STEPS_PER_DEG;
  doc["tilt_deg"] = tilt.currentPosition() / STEPS_PER_DEG;
  doc["homed"] = homed;
  doc["estop"] = estop_latched || estop_active();
  doc["led_pwm"] = led_pwm;
  JsonArray q = doc["imu_quat"].to<JsonArray>();
  for (float v : imu_quat) q.add(v);
  serializeJson(doc, Serial);
  Serial.println();
}

bool home_axis(AccelStepper &motor, int limit_pin, float speed) {
  // Home toward the negative limit. This assumes the limit switch closes when
  // the mechanism reaches its negative stop; validate direction before use.
  motor.setMaxSpeed(speed);
  unsigned long start = millis();
  while (digitalRead(limit_pin) == HIGH && millis() - start < 12000) {
    motor.setSpeed(-speed);
    motor.runSpeed();
    if (estop_active()) return false;
  }
  if (digitalRead(limit_pin) == HIGH) return false;
  motor.setCurrentPosition(0);
  return true;
}

void home_all() {
  set_motor_enabled(true);
  bool ok_yaw = home_axis(yaw, PIN_YAW_LIMIT, 160.0f);
  bool ok_tilt = home_axis(tilt, PIN_TILT_LIMIT, 160.0f);
  homed = ok_yaw && ok_tilt;
  yaw.setMaxSpeed(MAX_SPEED);
  tilt.setMaxSpeed(MAX_SPEED);
  JsonDocument doc;
  doc["ok"] = homed;
  doc["homed"] = homed;
  serializeJson(doc, Serial);
  Serial.println();
}

void handle_command(JsonDocument &doc) {
  const char *cmd = doc["cmd"] | "";
  if (estop_latched || estop_active()) {
    if (strcmp(cmd, "clear_estop") == 0) {
      estop_latched = false;
      set_motor_enabled(true);
      JsonDocument out;
      out["ok"] = true;
      out["estop"] = false;
      serializeJson(out, Serial);
      Serial.println();
    } else {
      JsonDocument out;
      out["ok"] = false;
      out["error"] = "estop_active";
      serializeJson(out, Serial);
      Serial.println();
    }
    return;
  }
  if (strcmp(cmd, "home") == 0) {
    home_all();
  } else if (strcmp(cmd, "move") == 0) {
    float pan = constrain(doc["pan_deg"] | 0.0f, -PAN_LIMIT_DEG, PAN_LIMIT_DEG);
    float tilt_deg = constrain(doc["tilt_deg"] | 0.0f, -TILT_LIMIT_DEG, TILT_LIMIT_DEG);
    yaw.moveTo(lround(pan * STEPS_PER_DEG));
    tilt.moveTo(lround(tilt_deg * STEPS_PER_DEG));
    JsonDocument out;
    out["ok"] = true;
    out["queued"] = true;
    serializeJson(out, Serial);
    Serial.println();
  } else if (strcmp(cmd, "trigger") == 0) {
    digitalWrite(PIN_TRIGGER, HIGH);
    delayMicroseconds(10);
    digitalWrite(PIN_TRIGGER, LOW);
    JsonDocument out;
    out["ok"] = true;
    out["trigger"] = "pulse_10us";
    serializeJson(out, Serial);
    Serial.println();
  } else if (strcmp(cmd, "led") == 0) {
    led_pwm = constrain(doc["pwm"] | 0, 0, 255);
    analogWrite(PIN_LED, led_pwm);
    JsonDocument out;
    out["ok"] = true;
    out["led_pwm"] = led_pwm;
    serializeJson(out, Serial);
    Serial.println();
  } else if (strcmp(cmd, "status") == 0) {
    send_status();
  } else if (strcmp(cmd, "estop") == 0) {
    estop_latched = true;
    set_motor_enabled(false);
    JsonDocument out;
    out["ok"] = true;
    out["estop"] = true;
    serializeJson(out, Serial);
    Serial.println();
  } else {
    JsonDocument out;
    out["ok"] = false;
    out["error"] = "unknown_cmd";
    serializeJson(out, Serial);
    Serial.println();
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_YAW_EN, OUTPUT);
  pinMode(PIN_TILT_EN, OUTPUT);
  pinMode(PIN_YAW_LIMIT, INPUT_PULLUP);
  pinMode(PIN_TILT_LIMIT, INPUT_PULLUP);
  pinMode(PIN_ESTOP, INPUT_PULLUP);
  pinMode(PIN_TRIGGER, OUTPUT);
  pinMode(PIN_LED, OUTPUT);
  digitalWrite(PIN_TRIGGER, LOW);
  digitalWrite(PIN_LED, LOW);
  set_motor_enabled(false);
  yaw.setMaxSpeed(MAX_SPEED);
  tilt.setMaxSpeed(MAX_SPEED);
  yaw.setAcceleration(2000.0f);
  tilt.setAcceleration(2000.0f);
  Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL);
  imu_ok = bno.begin();
  if (imu_ok) {
    bno.enableReport(SH2_GAME_ROTATION_VECTOR);
  }
}

void loop() {
  if (estop_active()) {
    if (!estop_latched) {
      estop_latched = true;
      set_motor_enabled(false);
    }
  }
  if (!estop_latched) {
    yaw.run();
    tilt.run();
  }
  if (imu_ok) {
    sh2_SensorValue_t event;
    if (bno.getSensorEvent(&event) && event.sensorId == SH2_GAME_ROTATION_VECTOR) {
      imu_quat[0] = event.un.gameRotationVector.real;
      imu_quat[1] = event.un.gameRotationVector.i;
      imu_quat[2] = event.un.gameRotationVector.j;
      imu_quat[3] = event.un.gameRotationVector.k;
    }
  }
  if (Serial.available()) {
    String line = Serial.readStringUntil('\n');
    line.trim();
    if (!line.isEmpty()) {
      JsonDocument doc;
      if (!deserializeJson(doc, line)) {
        handle_command(doc);
      } else {
        Serial.println("{\"ok\":false,\"error\":\"bad_json\"}");
      }
    }
  }
}
