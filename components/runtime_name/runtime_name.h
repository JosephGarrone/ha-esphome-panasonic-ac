#pragma once

#include "esphome/components/text/text.h"
#include "esphome/core/component.h"
#include "esphome/core/preferences.h"

namespace esphome {
namespace runtime_name {

static const size_t HOSTNAME_MAX = 31;
static const size_t FRIENDLY_NAME_MAX = 63;

class RuntimeName;

class RuntimeNameText : public text::Text {
 public:
  RuntimeNameText(RuntimeName *parent, bool friendly) : parent_(parent), friendly_(friendly) {}

 protected:
  void control(const std::string &value) override;

  RuntimeName *parent_;
  bool friendly_;
};

class RuntimeName : public Component {
 public:
  void setup() override;
  void dump_config() override;
  // Before Wi-Fi, mDNS, the API and the web server read the name
  float get_setup_priority() const override { return setup_priority::BUS; }

  void set_hostname_text(RuntimeNameText *t) { this->hostname_text_ = t; }
  void set_friendly_name_text(RuntimeNameText *t) { this->friendly_name_text_ = t; }

  // Validates, stores and reboots. Returns false if the value was rejected.
  bool set_name(const std::string &value, bool friendly);

  static bool valid_hostname(const std::string &value);

 protected:
  struct Stored {
    char hostname[HOSTNAME_MAX + 1];
    char friendly_name[FRIENDLY_NAME_MAX + 1];
  };

  void apply_();

  ESPPreferenceObject pref_;
  Stored stored_{};
  RuntimeNameText *hostname_text_{nullptr};
  RuntimeNameText *friendly_name_text_{nullptr};
};

}  // namespace runtime_name
}  // namespace esphome
