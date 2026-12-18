#define BLYNK_TEMPLATE_ID   "YOUR_TEMPLATE_ID"
#define BLYNK_TEMPLATE_NAME "CableFaultMonitor"
#define BLYNK_AUTH_TOKEN    "YOUR_AUTH_TOKEN"

#include <Arduino.h>
#include <WiFi.h>
#include <HTTPClient.h>
#include <Wire.h>
#include <BlynkSimpleEsp32.h>
#include <LiquidCrystal_I2C.h>
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>
#include <HX711.h>
#include <OneWire.h>
#include <DallasTemperature.h>
#include "model.h"

char ssid[] = "YOUR_WIFI_NAME";
char pass[] = "YOUR_WIFI_PASSWORD";
// Replace with your PC's local IP address (run `ipconfig` in terminal to find it)
const char* API_URL = "http://YOUR_PC_IP:8000/api/readings";

#define SOIL_PIN     34
#define HX711_DOUT   18
#define HX711_SCK    19
#define TEMP_PIN     4
#define BUZZER_PIN   25

const int ADC_DRY = 3200;
const int ADC_WET = 1400;
const float STRAIN_FACTOR = 1.0;

LiquidCrystal_I2C lcd(0x27, 16, 2);
Adafruit_MPU6050 mpu;
HX711 scale;
OneWire oneWire(TEMP_PIN);
DallasTemperature tempSensor(&oneWire);
Eloquent::ML::Port::RandomForest rfModel;

float prevTilt = 0.0;
unsigned long prevTime = 0;
const char* RISK_NAMES[] = {"STABLE", "WATCH", "WARNING", "CRITICAL"};

void postToBackend(float si, float tr, float strain, float temp) {
  if (WiFi.status() == WL_CONNECTED) {
    HTTPClient http;
    http.begin(API_URL);
    http.addHeader("Content-Type", "application/json");
    String payload = "{\"si\":" + String(si, 3) +
                     ",\"tr\":" + String(tr, 4) +
                     ",\"strain\":" + String(strain, 1) +
                     ",\"temp\":" + String(temp, 2) +
                     ",\"source\":\"ESP32\"}";
    http.POST(payload);
    http.end();
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(BUZZER_PIN, OUTPUT);
  digitalWrite(BUZZER_PIN, LOW);
  lcd.init();
  lcd.backlight();
  lcd.print("Cable Monitor");
  mpu.begin();
  scale.begin(HX711_DOUT, HX711_SCK);
  tempSensor.begin();
  Blynk.begin(BLYNK_AUTH_TOKEN, ssid, pass);
  prevTime = millis();
  lcd.clear();
}

void loop() {
  Blynk.run();
  int rawSoil = analogRead(SOIL_PIN);
  float si = constrain((float)(ADC_DRY - rawSoil) / (float)(ADC_DRY - ADC_WET), 0.0, 1.0);

  sensors_event_t a, g, temp;
  mpu.getEvent(&a, &g, &temp);
  float tilt = atan2(a.acceleration.x, a.acceleration.z) * 180.0 / PI;
  unsigned long now = millis();
  float dtHours = max((now - prevTime) / 3600000.0f, 0.0001f);
  float tr = fabs(tilt - prevTilt) / dtHours;
  prevTilt = tilt;
  prevTime = now;

  float strain = scale.is_ready() ? fabs(scale.read() * 0.001 * STRAIN_FACTOR) : 0.0;
  tempSensor.requestTemperatures();
  float soilTemp = tempSensor.getTempCByIndex(0);
  if (soilTemp == DEVICE_DISCONNECTED_C) soilTemp = 28.0;

  float features[4] = {si, tr, strain, soilTemp};
  int finalRisk = rfModel.predict(features);

  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("RISK: ");
  lcd.print(RISK_NAMES[finalRisk]);
  lcd.setCursor(0, 1);
  lcd.print("Si:");
  lcd.print(si, 2);
  lcd.print(" Tr:");
  lcd.print(tr, 2);
  digitalWrite(BUZZER_PIN, finalRisk >= 2 ? HIGH : LOW);

  Blynk.virtualWrite(V0, finalRisk);
  Blynk.virtualWrite(V1, si);
  Blynk.virtualWrite(V2, tr);
  Blynk.virtualWrite(V3, strain);
  Blynk.virtualWrite(V4, soilTemp);

  postToBackend(si, tr, strain, soilTemp);
  delay(2000);
}
