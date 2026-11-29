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
  "snakesafe-demo-a050939/dhanusha/stock";

const char* heartbeatTopic =
  "snakesafe-demo-a050939/dhanusha/heartbeat";

// ====================================
// HOSPITAL INFORMATION
// ====================================

const char* hospitalId = "DHANUSHA_01";
const char* hospitalName = "DHANUSHA Hospital";

// ====================================
// WOKWI WI-FI
// ====================================

const char* ssid = "Wokwi-GUEST";
const char* password = "";

// ====================================
// SIMULATED STOCK AND BUTTON
// ====================================

const int sensorPin = 18;

int stock = 15;

bool previousPressed = false;

unsigned long lastPressTime = 0;

const unsigned long debounceInterval = 200;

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
    "dhanusha-esp32-" +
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