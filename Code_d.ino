// ------------------------------------
// 1. LIBRARIES
// ------------------------------------
#include <WiFi.h>
#include <HTTPClient.h>
#include <DHT.h>
#include <MQUnifiedsensor.h>

// ------------------------------------
// 2. PIN DEFINITIONS & SENSOR CONFIG
// ------------------------------------

// --- DHT11 Sensor ---
#define DHTPIN 16
#define DHTTYPE DHT11
DHT dht(DHTPIN, DHTTYPE);

// --- Ultrasonic Sensor ---
#define TRIG_PIN 5
#define ECHO_PIN 18 // protected by voltage divider

// --- MQ-135 Gas Sensor ---
#define BOARD_MODEL "ESP-32"
#define VOLTAGE_RESOLUTION 3.3
#define ADC_BIT_RESOLUTION 12
#define MQ_PIN 34
#define TYPE_MQ "MQ-135"
#define RATIO_MQ135_CLEAN_AIR 3.6

MQUnifiedsensor MQ135(BOARD_MODEL, VOLTAGE_RESOLUTION, ADC_BIT_RESOLUTION, MQ_PIN, TYPE_MQ);

// Regression constants
#define CO_A  605.18
#define CO_B -3.918
#define NH3_A 1000.0
#define NH3_B -2.45

// ------------------------------------
// 3. Wi-Fi & Server CONFIG
// ------------------------------------
const char* WIFI_SSID = "POCO M6 Pro 5G";
const char* WIFI_PASSWORD = "vishnu2006";

// Flask server running on Laptop A
const char* FLASK_SERVER = "http://192.168.154.168:5000/data";  // 👈 change IP

// ------------------------------------
// 4. GLOBAL VARIABLES
// ------------------------------------
float humidity = 0.0;
float temperatureC = 0.0;
long duration;
float distanceCm = 0.0;
double co_ppm = 0.0;
double nh3_ppm = 0.0;

// ------------------------------------
// 5. SETUP
// ------------------------------------
void setup() {
  Serial.begin(115200);
  Serial.println("\n--- Starting Smart Environmental Monitor ---");

  // --- Wi-Fi ---
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  Serial.print("Connecting to Wi-Fi ");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\n✅ Connected to Wi-Fi!");
  Serial.print("ESP32 IP Address: ");
  Serial.println(WiFi.localIP());

  // --- DHT Setup ---
  dht.begin();

  // --- Ultrasonic Setup ---
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  digitalWrite(TRIG_PIN, LOW);

  // --- MQ-135 Setup ---
  MQ135.init();
  MQ135.setRL(10);
  MQ135.setRegressionMethod(1); // Exponential regression

  // --- MQ135 Calibration ---
  Serial.print("Calibrating MQ-135...");
  float calcR0 = 0;
  for (int i = 1; i <= 10; i++) {
    MQ135.update();
    calcR0 += MQ135.calibrate(RATIO_MQ135_CLEAN_AIR);
    Serial.print(".");
    delay(500);
  }
  MQ135.setR0(calcR0 / 10);
  Serial.println(" done!");
  if (isinf(calcR0) || calcR0 == 0) {
    Serial.println("❌ MQ-135 Calibration failed! Check wiring!");
  }
}

// ------------------------------------
// 6. LOOP
// ------------------------------------
void loop() {
  // --- DHT11: Temperature and Humidity ---
  humidity = dht.readHumidity();
  temperatureC = dht.readTemperature();

  if (isnan(humidity) || isnan(temperatureC)) {
    Serial.println("DHT11 read error!");
    delay(2000);
    return;
  }

  // --- MQ135: Gas Concentrations ---
  MQ135.update();
  MQ135.setA(CO_A); MQ135.setB(CO_B);
  co_ppm = MQ135.readSensor();

  MQ135.setA(NH3_A); MQ135.setB(NH3_B);
  nh3_ppm = MQ135.readSensor();

  // --- Ultrasonic Sensor ---
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);

  duration = pulseIn(ECHO_PIN, HIGH, 30000); // 30ms timeout
  distanceCm = duration * 0.034 / 2;

  // --- Print all readings ---
  Serial.println("------------------------------------------");
  Serial.print("🌡 Temp: "); Serial.print(temperatureC); Serial.print(" °C | ");
  Serial.print("💧 Hum: "); Serial.print(humidity); Serial.println(" %");
  Serial.print("💨 CO: "); Serial.print(co_ppm); Serial.print(" ppm | ");
  Serial.print("💨 NH3: "); Serial.print(nh3_ppm); Serial.println(" ppm");
  Serial.print("📏 Distance: "); Serial.print(distanceCm); Serial.println(" cm");

  // --- Send data to Flask server ---
  if (WiFi.status() == WL_CONNECTED) {
    HTTPClient http;
    http.begin(FLASK_SERVER);
    http.addHeader("Content-Type", "application/json");

    // Create JSON data
    String jsonData = "{\"Temperature\": " + String(temperatureC, 2) +
                      ", \"Humidity\": " + String(humidity, 2) +
                      ", \"CO\": " + String(co_ppm, 2) +
                      ", \"NH3\": " + String(nh3_ppm, 2) + "}";

    int httpResponseCode = http.POST(jsonData);

    if (httpResponseCode > 0) {
      String response = http.getString();
      Serial.println("✅ Server Response: " + response);
    } else {
      Serial.print("❌ Error Sending Data: ");
      Serial.println(httpResponseCode);
    }

    http.end();
  } else {
    Serial.println("⚠️ Wi-Fi Disconnected!");
  }

  delay(3000); // send every 3 sec
}




