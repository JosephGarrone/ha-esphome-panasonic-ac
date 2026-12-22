#include "runtime_name.h"

#include <cstring>

#include "esphome/core/application.h"
#include "esphome/core/hal.h"
#include "esphome/core/helpers.h"
#include "esphome/core/log.h"

namespace esphome {
namespace runtime_name {

static const char *const TAG = "runtime_name";
static const uint32_t PREF_KEY = 0x524E414DUL;  // "RNAM"

#ifdef ESPHOME_NAME_ADD_MAC_SUFFIX
static const size_t SUFFIX_LEN = 7;  // "-" + 6 MAC characters, filled in by Application::pre_setup()
#else
static const size_t SUFFIX_LEN = 0;
#endif

// Application keeps StringRefs to these, so they must live for the whole run
static char hostname_buf[HOSTNAME_MAX + SUFFIX_LEN + 1];
static char friendly_buf[FRIENDLY_NAME_MAX + SUFFIX_LEN + 1];

void RuntimeNameText::control(const std::string &value) {
  if (this->parent_->set_name(value, this->friendly_))
    this->publish_state(value);
}

bool RuntimeName::valid_hostname(const std::string &value) {
  if (value.empty() || value.size() > HOSTNAME_MAX || value.front() == '-' || value.back() == '-')
    return false;
  for (char c : value) {
    if (!((c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '-'))
      return false;
  }
  return true;
}

void RuntimeName::setup() {
  this->pref_ = global_preferences->make_preference<Stored>(PREF_KEY);
  if (!this->pref_.load(&this->stored_))
    memset(&this->stored_, 0, sizeof(this->stored_));
  this->stored_.hostname[HOSTNAME_MAX] = '\0';
  this->stored_.friendly_name[FRIENDLY_NAME_MAX] = '\0';

  // Ignore a stored hostname that is not valid any more, e.g. written by an older firmware
  if (this->stored_.hostname[0] != '\0' && !valid_hostname(this->stored_.hostname)) {
    ESP_LOGW(TAG, "Ignoring invalid stored hostname");
    this->stored_.hostname[0] = '\0';
  }

  this->apply_();

  // Show the name without the MAC suffix, that is what the user typed
  if (this->hostname_text_ != nullptr) {
    std::string shown(App.get_name().c_str(), App.get_name().size() - (App.is_name_add_mac_suffix_enabled() ? SUFFIX_LEN : 0));
    this->hostname_text_->publish_state(shown);
  }
  if (this->friendly_name_text_ != nullptr) {
    std::string shown(App.get_friendly_name().c_str(),
                      App.get_friendly_name().size() -
                          (App.is_name_add_mac_suffix_enabled() && !App.get_friendly_name().empty() ? SUFFIX_LEN : 0));
    this->friendly_name_text_->publish_state(shown);
  }
}

void RuntimeName::apply_() {
  const bool has_host = this->stored_.hostname[0] != '\0';
  const bool has_friendly = this->stored_.friendly_name[0] != '\0';
  if (!has_host && !has_friendly)
    return;

  // Start from the compiled-in names, which already carry the MAC suffix if it is enabled
  // (clamped: ESPHome allows a longer friendly_name than the 63 characters stored here)
  size_t host_len = std::min(App.get_name().size(), sizeof(hostname_buf) - 1);
  memcpy(hostname_buf, App.get_name().c_str(), host_len);
  size_t friendly_len = std::min(App.get_friendly_name().size(), sizeof(friendly_buf) - 1);
  memcpy(friendly_buf, App.get_friendly_name().c_str(), friendly_len);

  if (has_host) {
    size_t n = strnlen(this->stored_.hostname, HOSTNAME_MAX);
    memcpy(hostname_buf, this->stored_.hostname, n);
    if (SUFFIX_LEN > 0) {
      memcpy(hostname_buf + n, "-000000", SUFFIX_LEN);
    }
    host_len = n + SUFFIX_LEN;
  }
  if (has_friendly) {
    size_t n = strnlen(this->stored_.friendly_name, FRIENDLY_NAME_MAX);
    memcpy(friendly_buf, this->stored_.friendly_name, n);
    if (SUFFIX_LEN > 0) {
      memcpy(friendly_buf + n, " 000000", SUFFIX_LEN);
    }
    friendly_len = n + SUFFIX_LEN;
  }
  hostname_buf[host_len] = '\0';
  friendly_buf[friendly_len] = '\0';

  App.pre_setup(hostname_buf, host_len, friendly_buf, friendly_len);
  ESP_LOGI(TAG, "Using hostname '%s'", hostname_buf);
}

bool RuntimeName::set_name(const std::string &value, bool friendly) {
  if (friendly) {
    if (value.empty() || value.size() > FRIENDLY_NAME_MAX) {
      ESP_LOGW(TAG, "Friendly name must be 1-%u characters", (unsigned) FRIENDLY_NAME_MAX);
      return false;
    }
    if (value == this->stored_.friendly_name)
      return true;
    memset(this->stored_.friendly_name, 0, sizeof(this->stored_.friendly_name));
    memcpy(this->stored_.friendly_name, value.data(), value.size());
  } else {
    if (!valid_hostname(value)) {
      ESP_LOGW(TAG, "Hostname must be 1-%u characters of a-z, 0-9 and '-', not starting or ending with '-'",
               (unsigned) HOSTNAME_MAX);
      return false;
    }
    if (value == this->stored_.hostname)
      return true;
    memset(this->stored_.hostname, 0, sizeof(this->stored_.hostname));
    memcpy(this->stored_.hostname, value.data(), value.size());
  }

  this->pref_.save(&this->stored_);
  global_preferences->sync();
  ESP_LOGI(TAG, "%s set to '%s', restarting", friendly ? "Friendly name" : "Hostname", value.c_str());
  this->set_timeout("reboot", 1000, []() { App.safe_reboot(); });
  return true;
}

void RuntimeName::dump_config() {
  ESP_LOGCONFIG(TAG,
                "Runtime name:\n"
                "  Hostname: %s%s\n"
                "  Friendly name: %s%s",
                App.get_name().c_str(), this->stored_.hostname[0] ? " (set at run time)" : "",
                App.get_friendly_name().c_str(), this->stored_.friendly_name[0] ? " (set at run time)" : "");
}

}  // namespace runtime_name
}  // namespace esphome
