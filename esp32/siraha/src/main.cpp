#include <Arduino.h>
#include <WiFi.h>
#include <PubSubClient.h>
WiFiClient wifiClient;
PubSubClient mqtt(wifiClient);

// ====================================
// MQTT SETTINGS
// ====================================

//const char* mqttServer = "test.mosquitto.org";
//const char* mqttServer = "host.wokwi.internal";
const char* mqttServer = "broker.emqx.io";
const int mqttPort = 1883;

const char* mqttTopic =
  "snakesafe-demo-a050939/siraha/stock";

const char* heartbeatTopic =
  "snakesafe-demo-a050939/siraha/heartbeat";

// ====================================
// HOSPITAL INFORMATION
// ====================================

const char* hospitalId = "SIRAHA_01";
const char* hospitalName = "SIRAHA Hospital";

// ====================================
// WOKWI WI-FI
// ====================================

const char* ssid = "Wokwi-GUEST";
const char* password = "";

// ====================================
// SIMULATED STOCK AND BUTTON
// ====================================

const int sensorPin = 18;

int stock = 10;

bool previousPressed = false;

unsigned long lastPressTime = 0;

const unsigned long debounceInterval = 200;
// ====================================
// FT14 - BUTTON RESPONSE TIME TEST
// ====================================

volatile uint32_t buttonSignalTime = 0;
volatile bool buttonSignalCaptured = false;
portMUX_TYPE buttonMux = portMUX_INITIALIZER_UNLOCKED;

unsigned int buttonTestCount = 0;

void IRAM_ATTR captureButtonSignal() {
   portENTER_CRITICAL_ISR(&buttonMux); // NEW
  if (!buttonSignalCaptured) {
    buttonSignalTime = micros();
    buttonSignalCaptured = true;
  }
    portEXIT_CRITICAL_ISR(&buttonMux); // NEW
}

// ====================================
// HEARTBEAT SETTINGS
// ====================================

const unsigned long heartbeatInterval = 30000;

unsigned long lastHeartbeatTime = 0;

// ====================================
// RECONNECTION SETTINGS
// ====================================

const unsigned long reconnectInterval = 5000;

unsigned long lastReconnectAttempt = 0;

unsigned long lastWiFiAttempt = 0;

// ====================================
// SEND STOCK
// ====================================

void sendStock() {

  if (!mqtt.connected()) {
    Serial.println(
      "Stock publish skipped: MQTT disconnected"
    );
    return;
  }

  String message = String(stock);

  bool sent = mqtt.publish(
    mqttTopic,
    message.c_str()
  );

  if (sent) {
    Serial.print("Stock publish accepted: ");
    Serial.println(stock);
  } else {
    Serial.println("Stock publish failed");
    Serial.print("MQTT state: ");
    Serial.println(mqtt.state());
  }
}

// ====================================
// SEND HEARTBEAT
// ====================================

void sendHeartbeat() {

  unsigned long now = millis();

  if (!mqtt.connected()) {
    Serial.println(
      "Heartbeat skipped: MQTT disconnected"
    );
    return;
  }

  bool sent = mqtt.publish(
    heartbeatTopic,
    hospitalId
  );

  if (sent) {

    Serial.print("Heartbeat publish accepted: ");
    Serial.println(hospitalId);

  } else {

    Serial.println("Heartbeat publish failed");

    Serial.print("MQTT state: ");
    Serial.println(mqtt.state());
  }

  Serial.print("ESP32 simulation time (ms): ");
  Serial.println(now);
}

// ====================================
// CONNECT WI-FI
// ====================================
void maintainWiFi() {

  static bool ipPrinted = false;

  if (WiFi.status() == WL_CONNECTED) {

    if (!ipPrinted) {
      Serial.println("WiFi Connected!");
      Serial.print("IP Address: ");
      Serial.println(WiFi.localIP());
      ipPrinted = true;
    }

    return;
  }

  ipPrinted = false;



  // Do not restart WiFi while it is connecting
  if (WiFi.status() == WL_IDLE_STATUS) {
    return;
  }

  unsigned long now = millis();

  if (now - lastWiFiAttempt < 10000) {
    return;
  }

  lastWiFiAttempt = now;

  Serial.println("Retrying WiFi connection...");

  WiFi.disconnect();
  WiFi.begin(ssid, password, 6);
}

// ====================================
// CONNECT MQTT
// ====================================

void connectMQTT() {

  if (mqtt.connected()) {
    return;
  }

  if (WiFi.status() != WL_CONNECTED) {
    return;
  }

  unsigned long now = millis();

  if (lastReconnectAttempt != 0 &&
      now - lastReconnectAttempt < reconnectInterval) {
    return;
  }

  lastReconnectAttempt = now;

  Serial.println("Connecting to MQTT...");

  String clientId =
    "siraha-esp32-" +
    String(random(100000, 999999));

  if (mqtt.connect(clientId.c_str())) {

    Serial.println("MQTT Connected!");

    // Publish current stock after reconnecting
    sendStock();

    // Send heartbeat immediately
    sendHeartbeat();

    lastHeartbeatTime = millis();

  } else {

    Serial.print("MQTT connection failed. State: ");
    Serial.println(mqtt.state());
  }
}

// ====================================
// SETUP
// ====================================

void setup() {

  Serial.begin(115200);

  pinMode(sensorPin, INPUT_PULLUP);
  // FT14 - Capture button signal timestamp
attachInterrupt(
  digitalPinToInterrupt(sensorPin),
  captureButtonSignal,
  FALLING
);

  randomSeed(micros());

  Serial.println();
  Serial.println("============================");
  Serial.println("SNAKEBITE SAFE NEPAL");
  Serial.println(hospitalName);
  Serial.println("============================");

  WiFi.mode(WIFI_STA);

  WiFi.begin(ssid, password, 6);

  Serial.println("Connecting to WiFi...");

  mqtt.setServer(
    mqttServer,
    mqttPort
  );

  mqtt.setKeepAlive(15);

  mqtt.setSocketTimeout(5);

  Serial.print("Initial Stock: ");
  Serial.println(stock);
}

// ====================================
// MAIN LOOP
// ====================================

void loop() {

  // Maintain Wi-Fi connection
  maintainWiFi();

  // Maintain MQTT connection
  if (!mqtt.connected()) {
    connectMQTT();
  }

  // Process MQTT communication
  if (mqtt.connected()) {
    mqtt.loop();
  }

  // ====================================
  // BUTTON STOCK SIMULATION
  // ====================================

  bool pressed =
    digitalRead(sensorPin) == LOW;

  if (pressed &&
      !previousPressed &&
      millis() - lastPressTime > debounceInterval) {

    lastPressTime = millis();
    // FT14 - Measure button detection response time
uint32_t detectionTime = 0;
uint32_t capturedTime = 0;
bool validMeasurement = false;

portENTER_CRITICAL(&buttonMux);

if (buttonSignalCaptured) {
  detectionTime = micros();
  capturedTime = buttonSignalTime;
  buttonSignalCaptured = false;
  validMeasurement = true;
}

portEXIT_CRITICAL(&buttonMux);

if (validMeasurement) {

  uint32_t responseTime =
    detectionTime - capturedTime;

  float responseMs = responseTime / 1000.0;

  buttonTestCount++;

  Serial.print("FT14 Test: ");
  Serial.println(buttonTestCount);

  Serial.print("Button Response Time (ms): ");
  Serial.println(responseMs, 4);

  if (responseMs <= 100.0) {
    Serial.println("Deadline: PASS");
  } else {
    Serial.println("Deadline: FAIL");
  }
}

    if (stock > 0) {

      stock--;

      Serial.print("New Stock: ");
      Serial.println(stock);

      sendStock();

      if (stock <= 2) {
        Serial.println("WARNING: LOW STOCK!");
      }

      if (stock == 0) {
        Serial.println("OUT OF STOCK!");
      }
    }
  }

  previousPressed = pressed;
  // FT14 - Clear pending timestamp when button is released
if (!pressed) {
  portENTER_CRITICAL(&buttonMux);

  if (digitalRead(sensorPin) == HIGH) {
    buttonSignalCaptured = false;
  }

  portEXIT_CRITICAL(&buttonMux);
}

  // ====================================
  // PERIODIC HEARTBEAT
  // ====================================

  unsigned long now = millis();

  if (mqtt.connected() &&
      now - lastHeartbeatTime >= heartbeatInterval) {

    sendHeartbeat();

    lastHeartbeatTime = millis();
  }

  delay(30);



    // NEW CODE START
    if (Serial.available() > 0) {
        char command = Serial.read();

        if (command == 'D' || command == 'd') {
            if (stock > 0) {
                stock--;
                Serial.print("Stock deducted: ");
                Serial.println(stock);
                sendStock();
            }
        }
    }
  }