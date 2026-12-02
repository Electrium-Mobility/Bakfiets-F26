/**************************************************************************
  Bakfiets F26: CAN raw dump
  Prints every CAN message exactly as received. No decoding.
  Use it first, to check the wiring and VESC settings before decoding anything.

  Wiring: ESP32-S3 GPIO 17 -> CAN Pal TX, GPIO 18 -> CAN Pal RX, 3.3V and GND.
          CAN Pal CANH/CANL/GND -> VESC CAN header pins 3 / 2 / 1.
  VESC Tool: CAN Mode VESC, 500K, status messages enabled.
  Serial Monitor: 115200.
 **************************************************************************/

#include <Arduino.h>

#pragma GCC diagnostic ignored "-Wmissing-field-initializers"
#include "driver/twai.h"

#define CAN_TX_PIN 17
#define CAN_RX_PIN 18

unsigned long lastStatus = 0;
unsigned long messageCount = 0;

void setup() {
  Serial.begin(115200);

  // NORMAL mode so the ESP32 sends the ACK bit. 500 kbit/s must match the VESC.
  twai_general_config_t g_config = TWAI_GENERAL_CONFIG_DEFAULT((gpio_num_t)CAN_TX_PIN, (gpio_num_t)CAN_RX_PIN, TWAI_MODE_NORMAL);
  twai_timing_config_t t_config = TWAI_TIMING_CONFIG_500KBITS();
  twai_filter_config_t f_config = TWAI_FILTER_CONFIG_ACCEPT_ALL();

  if (twai_driver_install(&g_config, &t_config, &f_config) != ESP_OK || twai_start() != ESP_OK) {
    Serial.println("CAN: failed to start");
    while (true) {
      delay(1000);
    }
  }
  Serial.println("CAN: started at 500 kbit/s");
}

void loop() {
  // Print every waiting message: ID, length, data bytes in hex
  twai_message_t message;
  while (twai_receive(&message, 0) == ESP_OK) {
    messageCount++;
    Serial.printf("ID 0x%08lX  %s  len %d  data:",
                  (unsigned long)message.identifier,
                  message.extd ? "ext" : "std",
                  message.data_length_code);
    for (int i = 0; i < message.data_length_code; i++) {
      Serial.printf(" %02X", message.data[i]);
    }
    Serial.println();
  }

  // Once a second: how many messages arrived, and the error counters
  if (millis() - lastStatus >= 1000) {
    lastStatus = millis();
    twai_status_info_t status;
    twai_get_status_info(&status);
    Serial.printf("--- %lu messages/s | state %d | TX errors %lu | RX errors %lu | bus errors %lu ---\n",
                  messageCount, (int)status.state,
                  (unsigned long)status.tx_error_counter,
                  (unsigned long)status.rx_error_counter,
                  (unsigned long)status.bus_error_count);
    messageCount = 0;
  }
}