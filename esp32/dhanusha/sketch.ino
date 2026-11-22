
#include <WiFi.h>
#include <PubSubClient.h>

WiFiClient wifiClient;
PubSubClient mqtt(wifiClient);

// MQTT settings
const char* mqttServer = "test.mosquitto.org";
const int mqttPort = 1883;

// Use the same unique prefix in Python
const char* mqttTopic =
  "snakesafe-demo-a050939/dhanusha/stock";

// Hospital
const char* hospitalId = "DHANUSHA_01";
const char* hospitalName = "Dhanusha Hospital";

// Wokwi WiFi
const char* ssid = "Wokwi-GUEST";
const char* password = "";

// Button and stock
const int sensorPin = 18;
int stock = 15;

bool previousPressed = false;
unsigned long lastPressTime = 0;

void connectMQTT() {
  while (!mqtt.connected()) {
    Serial.println("Connecting to MQTT...");

    String clientId = "dhanusha-esp32-" +
                      String(random(100000, 999999));

    if (mqtt.connect(clientId.c_str())) {
      Serial.println("MQTT Connected!");

      // Publish current simulated stock
      String message = String(stock);
      mqtt.publish(mqttTopic, message.c_str());
    } else {
      Serial.print("MQTT failed, state: ");
      Serial.println(mqtt.state());
      delay(2000);
    }
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(sensorPin, INPUT_PULLUP);

  Serial.println("SNAKEBITE SAFE NEPAL");
  Serial.println(hospitalName);

  WiFi.begin(ssid, password, 6);

  Serial.print("Connecting to WiFi");

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println();
  Serial.println("WiFi Connected!");

  mqtt.setServer(mqttServer, mqttPort);
  connectMQTT();

  Serial.print("Initial Stock: ");
  Serial.println(stock);
}

void loop() {
  if (!mqtt.connected()) {
    connectMQTT();
  }

  mqtt.loop();

  bool pressed = digitalRead(sensorPin) == LOW;

  if (pressed && !previousPressed &&
      millis() - lastPressTime > 200) {

    lastPressTime = millis();

    if (stock > 0) {
      stock--;

      String message = String(stock);

      bool published = mqtt.publish(
        mqttTopic,
        message.c_str()
      );

      Serial.print("New Stock: ");
      Serial.println(stock);

      if (published) {
        Serial.println("MQTT publish accepted");
      } else {
        Serial.println("MQTT publish failed");
      }

      if (stock <= 2) {
        Serial.println("WARNING: LOW STOCK!");
      }

      if (stock == 0) {
        Serial.println("OUT OF STOCK!");
      }
    }
  }

  previousPressed = pressed;
  delay(30);
}
