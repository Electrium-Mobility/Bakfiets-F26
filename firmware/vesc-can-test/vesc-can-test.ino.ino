/**************************************************************************
  Bakfiets F26: VESC over CAN test (#22)
  Listens to the status messages the VESC broadcasts on CAN and prints
  speed, battery voltage, current and temperatures to the Serial Monitor.

  Hardware:
    ESP32-S3 GPIO 17 (CAN TX)  -> transceiver TX (CTX / TXD)
    ESP32-S3 GPIO 18 (CAN RX)  -> transceiver RX (CRX / RXD)
    Transceiver CANH / CANL    -> VESC CAN header: CAN-H pin 3, CAN-L pin 2
    GND                        -> VESC CAN header GND pin 1 (shared ground)
    Use a 3.3 V transceiver (e.g. Adafruit CAN Pal). The ESP32-S3 pins are not 5 V tolerant.

  VESC Tool, App Settings > General:
    CAN Mode: VESC, CAN Baud Rate: 500K,
    CAN Status Messages: enable Status 1, 4, 5 and 6 (about 50 Hz)

  Board: ESP32-S3 (Tools > Board > ESP32S3 Dev Module), USB CDC On Boot: Enabled.
  Serial Monitor: 115200.
  Based on Espressif's TWAIreceive example, made non-blocking.
  Message layouts checked against VESC firmware 7.00 (comm/comm_can.c).
 **************************************************************************/

#include <Arduino.h>

#pragma GCC diagnostic ignored "-Wmissing-field-initializers"
#include "driver/twai.h"

//****************************************************************************************************************
// SETTINGS
//****************************************************************************************************************

// CAN pins (free now that we use CAN instead of UART)
#define CAN_TX_PIN 17
#define CAN_RX_PIN 18

// Motor and wheel, used to turn ERPM into km/h
#define POLE_PAIRS        23      // PLACEHOLDER: measure it (ERPM / wheel RPM) and update
#define WHEEL_DIAMETER_M  0.61    // 24" wheel. Measure the outside of the tire for accuracy

// Battery range for the percentage, matching the VESC Tool cutoffs from the motor test
#define BATTERY_EMPTY_V   37.2
#define BATTERY_FULL_V    50.4

// How often to print, and how long without messages counts as "no VESC"
#define PRINT_MS          500
#define TIMEOUT_MS        1000

// Brake lever on the VESC's ADC2. "Pulled" = the signal crosses this voltage (the VESC kill switch uses the same 1.65 V)
#define BRAKE_THRESHOLD_V  1.65
// true if the signal goes HIGH when the lever is pulled (Kill Switch Mode "ADC2 High"), false if it goes LOW
#define BRAKE_ACTIVE_HIGH  true

// Set to true to also print every raw message (useful for the very first test)
#define PRINT_RAW         false

//****************************************************************************************************************
// VESC CAN MESSAGES
// A VESC message ID is 29 bits: (message type << 8) | VESC ID. Numbers are big-endian (most significant byte first).
//****************************************************************************************************************

#define CAN_PACKET_STATUS    9    // ERPM (int32), motor current x10 (int16), duty x1000 (int16)
#define CAN_PACKET_STATUS_4  16   // FET temp x10, motor temp x10, battery current x10, PID pos x50 (all int16)
#define CAN_PACKET_STATUS_5  27   // tachometer (int32), battery voltage x10 (int16), reserved (int16)
#define CAN_PACKET_STATUS_6  58   // ADC1 V x1000, ADC2 V x1000, ADC3 V x1000, PPM x1000 (all int16)

// Latest values from the VESC
struct VescData {
  int32_t erpm = 0;
  float motorCurrent = 0;    // A
  float duty = 0;            // 0 to 1
  float fetTemp = 0;         // deg C
  float motorTemp = 0;       // deg C
  float batteryCurrent = 0;  // A
  float batteryVoltage = 0;  // V
  float throttleVoltage = 0; // V on ADC1 (throttle)
  float brakeVoltage = 0;    // V on ADC2 (brake lever)
  bool haveStatus1 = false;  // true once each status type has arrived at least once
  bool haveStatus4 = false;
  bool haveStatus5 = false;
  bool haveAdc = false;      // Status 6
  int vescId = -1;           // ID of the VESC we heard from
  unsigned long lastMessage = 0;
};

VescData vesc;

bool canReady = false;
unsigned long lastPrint = 0;

//****************************************************************************************************************
// SETUP AND LOOP
//****************************************************************************************************************

void setup() {
  Serial.begin(115200);
  canReady = setupCan();
}

void loop() {
  if (!canReady) {
    return;
  }

  // Read every message waiting (never blocks)
  readCan();

  // Print a summary every PRINT_MS
  if (millis() - lastPrint >= PRINT_MS) {
    lastPrint = millis();
    printSummary();
  }
}

//****************************************************************************************************************
// CAN SETUP
//****************************************************************************************************************

bool setupCan() {
  // NORMAL mode, not LISTEN_ONLY: with only the ESP32 and the VESC on the bus,
  // the ESP32 has to acknowledge the VESC's messages or they count as errors.
  twai_general_config_t g_config = TWAI_GENERAL_CONFIG_DEFAULT((gpio_num_t)CAN_TX_PIN, (gpio_num_t)CAN_RX_PIN, TWAI_MODE_NORMAL);
  twai_timing_config_t t_config = TWAI_TIMING_CONFIG_500KBITS();   // must match the VESC's CAN Baud Rate
  twai_filter_config_t f_config = TWAI_FILTER_CONFIG_ACCEPT_ALL();

  if (twai_driver_install(&g_config, &t_config, &f_config) != ESP_OK) {
    Serial.println("CAN: failed to install driver");
    return false;
  }
  if (twai_start() != ESP_OK) {
    Serial.println("CAN: failed to start driver");
    return false;
  }

  Serial.println("CAN: started at 500 kbit/s, waiting for the VESC...");
  return true;
}

//****************************************************************************************************************
// CAN RECEIVE
//****************************************************************************************************************

// Read all waiting messages. A timeout of 0 means it returns immediately when the queue is empty.
void readCan() {
  twai_message_t message;
  while (twai_receive(&message, 0) == ESP_OK) {
    if (PRINT_RAW) {
      printRaw(message);
    }
    handleMessage(message);
  }
}

// Read a big-endian number out of the data bytes
int32_t readInt32(const uint8_t *data, int index) {
  return ((int32_t)data[index] << 24) | ((int32_t)data[index + 1] << 16) |
         ((int32_t)data[index + 2] << 8) | (int32_t)data[index + 3];
}

int16_t readInt16(const uint8_t *data, int index) {
  return (int16_t)(((uint16_t)data[index] << 8) | (uint16_t)data[index + 1]);
}

void handleMessage(const twai_message_t &message) {
  // VESC status messages use the extended (29-bit) ID and 8 data bytes
  if (!message.extd || message.rtr || message.data_length_code < 8) {
    return;
  }

  uint8_t packetType = (message.identifier >> 8) & 0xFF;
  uint8_t id = message.identifier & 0xFF;
  const uint8_t *d = message.data;

  switch (packetType) {
    case CAN_PACKET_STATUS:
      vesc.erpm = readInt32(d, 0);
      vesc.motorCurrent = readInt16(d, 4) / 10.0;
      vesc.duty = readInt16(d, 6) / 1000.0;
      vesc.haveStatus1 = true;
      break;

    case CAN_PACKET_STATUS_4:
      vesc.fetTemp = readInt16(d, 0) / 10.0;
      vesc.motorTemp = readInt16(d, 2) / 10.0;
      vesc.batteryCurrent = readInt16(d, 4) / 10.0;
      vesc.haveStatus4 = true;
      break;

    case CAN_PACKET_STATUS_5:
      vesc.batteryVoltage = readInt16(d, 4) / 10.0;
      vesc.haveStatus5 = true;
      break;

    case CAN_PACKET_STATUS_6:
      vesc.throttleVoltage = readInt16(d, 0) / 1000.0;
      vesc.brakeVoltage = readInt16(d, 2) / 1000.0;
      vesc.haveAdc = true;
      break;

    default:
      return;  // some other message type: ignore it
  }

  vesc.vescId = id;
  vesc.lastMessage = millis();
}

//****************************************************************************************************************
// CONVERSIONS
//****************************************************************************************************************

// ERPM -> wheel RPM -> km/h
float speedKmh() {
  float wheelRpm = (float)vesc.erpm / POLE_PAIRS;
  float circumference = PI * WHEEL_DIAMETER_M;      // metres per wheel turn
  return fabs(wheelRpm) * circumference * 60.0 / 1000.0;
}

// Battery voltage -> rough percentage (voltage sags under load, so it is an estimate)
float batteryPercent() {
  float v = vesc.batteryVoltage;
  if (v <= BATTERY_EMPTY_V) return 0;
  if (v >= BATTERY_FULL_V) return 100;
  return (v - BATTERY_EMPTY_V) / (BATTERY_FULL_V - BATTERY_EMPTY_V) * 100.0;
}

// Brake lever pulled? Compares the ADC2 voltage with the threshold, in the direction the lever works
bool brakePulled() {
  if (BRAKE_ACTIVE_HIGH) {
    return vesc.brakeVoltage > BRAKE_THRESHOLD_V;
  }
  return vesc.brakeVoltage < BRAKE_THRESHOLD_V;
}

//****************************************************************************************************************
// PRINTING
//****************************************************************************************************************

void printSummary() {
  if (vesc.vescId < 0 || millis() - vesc.lastMessage > TIMEOUT_MS) {
    printBusStatus();
    return;
  }

  Serial.printf("VESC %d | %5.1f km/h | ERPM %6ld | duty %5.1f%% | motor %5.1f A | "
                "battery %5.1f V (%3.0f%%) %5.1f A | FET %4.1f C | motor %4.1f C\n",
                vesc.vescId, speedKmh(), (long)vesc.erpm, vesc.duty * 100.0, vesc.motorCurrent,
                vesc.batteryVoltage, batteryPercent(), vesc.batteryCurrent,
                vesc.fetTemp, vesc.motorTemp);

  // Second line: throttle and brake (only if Status 6 is enabled in VESC Tool)
  if (vesc.haveAdc) {
    Serial.printf("        throttle %.2f V | brake %.2f V (%s)\n",
                  vesc.throttleVoltage, vesc.brakeVoltage, brakePulled() ? "PULLED" : "released");
  }

  // Any status type never received? Its values above are just the starting 0
  if (!vesc.haveStatus1 || !vesc.haveStatus4 || !vesc.haveStatus5 || !vesc.haveAdc) {
    Serial.print("        not received yet:");
    if (!vesc.haveStatus1) Serial.print(" Status 1 (speed)");
    if (!vesc.haveStatus4) Serial.print(" Status 4 (temperatures, battery current)");
    if (!vesc.haveStatus5) Serial.print(" Status 5 (battery voltage)");
    if (!vesc.haveAdc)     Serial.print(" Status 6 (throttle, brake)");
    Serial.println(" -> tick them in VESC Tool");
  }
}

// When nothing arrives, show why: wiring, baud rate, or status messages not enabled
void printBusStatus() {
  twai_status_info_t status;
  twai_get_status_info(&status);
  Serial.printf("No VESC messages | state %d | TX errors %lu | RX errors %lu | bus errors %lu\n",
                (int)status.state, (unsigned long)status.tx_error_counter,
                (unsigned long)status.rx_error_counter, (unsigned long)status.bus_error_count);
}

void printRaw(const twai_message_t &message) {
  Serial.printf("raw ID 0x%08lX (type %lu, VESC %lu) data:",
                (unsigned long)message.identifier,
                (unsigned long)((message.identifier >> 8) & 0xFF),
                (unsigned long)(message.identifier & 0xFF));
  for (int i = 0; i < message.data_length_code; i++) {
    Serial.printf(" %02X", message.data[i]);
  }
  Serial.println();
}