#include <DHT.h>

#define DHTPIN 7
#define DHTTYPE DHT11

DHT dht(DHTPIN, DHTTYPE);

// Pins
const int waterSensorPin = A0;
const int buzzerPin = 13;

// Thresholds (adjust after testing)
int waterLowThreshold = 300;   // dry condition
int waterHighThreshold = 800;  // full condition

void setup() {
  Serial.begin(9600);

  dht.begin();

  pinMode(waterSensorPin, INPUT);
  pinMode(buzzerPin, OUTPUT);

  digitalWrite(buzzerPin, LOW);
}

void loop() {

  // ---- DHT11 Reading ----
  float humidity = dht.readHumidity();
  float temperature = dht.readTemperature();

  // Check if readings failed
  if (isnan(humidity) || isnan(temperature)) {
    Serial.println("Failed to read from DHT sensor!");
  } else {
    Serial.print("Temperature: ");
    Serial.print(temperature);
    Serial.print(" °C  |  Humidity: ");
    Serial.print(humidity);
    Serial.println(" %");
  }

  // ---- Water Level Reading ----
  int waterLevel = analogRead(waterSensorPin);

  Serial.print("Water Level: ");
  Serial.println(waterLevel);

  // ---- Buzzer Logic ----
  if (waterLevel < waterLowThreshold) {
    Serial.println("Water LOW - Pump needed (Buzzer ON)");
    digitalWrite(buzzerPin, HIGH);
  }
  else if (waterLevel > waterHighThreshold) {
    Serial.println("Water FULL - Overflow alert (Buzzer ON)");
    digitalWrite(buzzerPin, HIGH);
  }
  else {
    Serial.println("Water level OK");
    digitalWrite(buzzerPin, LOW);
  }

  Serial.println("---------------------------");
  delay(2000);
}