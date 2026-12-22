#pragma once
#include <algorithm>
#include <cstring>
#include <string>
#include <vector>
#include "esphome/components/apc_ups/apc_ups.h"
#include "esphome/components/uart/uart_component.h"
#include "esphome/core/hal.h"

namespace esphome::apc_ups::testing {

class MockUART : public uart::UARTComponent {
 public:
  std::vector<uint8_t> rx;

  void write_array(const uint8_t *data, size_t len) override {}
  bool peek_byte(uint8_t *data) override {
    if (rx.empty())
      return false;
    *data = rx.front();
    return true;
  }
  bool read_array(uint8_t *data, size_t len) override {
    if (rx.size() < len)
      return false;
    std::copy_n(rx.begin(), len, data);
    rx.erase(rx.begin(), rx.begin() + len);
    return true;
  }
  size_t available() override { return rx.size(); }
  uart::UARTFlushResult flush() override { return uart::UARTFlushResult::UART_FLUSH_RESULT_SUCCESS; }
#if defined(USE_ESP8266) || defined(USE_ESP32)
  void load_settings(bool dump_config) override {}
#endif
  void check_logger_conflict() override {}
};

class TestableApcUps : public ApcUps {
 public:
  TestableApcUps() { this->set_uart_parent(&this->uart_); }

  // Runs the poll state machine for a request which is never answered
  void poll_without_response(ENUMPollingCommand cmd) {
    this->start_poll_(cmd);
    this->command_start_millis_ = millis() - COMMAND_TIMEOUT - 1;
    this->loop();
  }

  // Runs the poll state machine for a request answered by the given bytes
  void poll_with_response(ENUMPollingCommand cmd, const std::string &response) {
    this->start_poll_(cmd);
    this->uart_.rx.assign(response.begin(), response.end());
    this->loop();  // receive: STATE_POLL -> STATE_POLL_COMPLETE
    this->loop();  // check: STATE_POLL_COMPLETE -> STATE_POLL_CHECKED (or STATE_IDLE)
    if (this->state_ == STATE_POLL_CHECKED) {
      this->loop();  // decode
      this->loop();  // publish
    }
  }

  void decode_and_publish(ENUMPollingCommand cmd, const std::string &response) {
    for (size_t i = 0; i < 41; i++) {
      if (used_polling_commands_[i].length > 0 && used_polling_commands_[i].identifier == cmd) {
        last_polling_command_ = i;
        break;
      }
    }
    strncpy(reinterpret_cast<char *>(read_buffer_), response.c_str(), APC_UPS_READ_BUFFER_LENGTH - 1);
    state_ = STATE_POLL_CHECKED;
    loop();  // decode: STATE_POLL_CHECKED -> STATE_POLL_DECODED
    loop();  // publish: STATE_POLL_DECODED -> STATE_IDLE
  }

  std::string get_polling_command(ENUMPollingCommand cmd) {
    for (auto &used : used_polling_commands_) {
      if (used.length > 0 && used.identifier == cmd)
        return std::string(reinterpret_cast<char *>(used.command), used.length);
    }
    return "";
  }

  void decode_and_publish_bytes(ENUMPollingCommand cmd, const uint8_t *data, size_t len) {
    for (size_t i = 0; i < 41; i++) {
      if (used_polling_commands_[i].length > 0 && used_polling_commands_[i].identifier == cmd) {
        last_polling_command_ = i;
        break;
      }
    }
    size_t n = std::min(len, APC_UPS_READ_BUFFER_LENGTH - 1);
    memcpy(read_buffer_, data, n);
    read_buffer_[n] = 0;
    state_ = STATE_POLL_CHECKED;
    loop();
    loop();
  }

 protected:
  void start_poll_(ENUMPollingCommand cmd) {
    for (size_t i = 0; i < 41; i++) {
      if (this->used_polling_commands_[i].length > 0 && this->used_polling_commands_[i].identifier == cmd) {
        this->last_polling_command_ = i;
        break;
      }
    }
    this->read_pos_ = 0;
    this->command_start_millis_ = millis();
    this->state_ = STATE_POLL;
  }

  MockUART uart_;
};

}  // namespace esphome::apc_ups::testing
