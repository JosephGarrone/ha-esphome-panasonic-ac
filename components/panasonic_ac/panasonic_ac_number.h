#pragma once

#include <cmath>
#include "esphome/core/component.h"
#include "esphome/core/preferences.h"
#include "esphome/components/number/number.h"

namespace esphome {
namespace panasonic_ac {

// Temperature offset slider. The value survives a reboot; the static *_temperature_offset option is only the
// default until the slider is moved for the first time.
class PanasonicACNumber : public number::Number, public Component {
 public:
  void setup() override {
    this->pref_ = this->make_entity_preference<float>();
    float value;
    if (this->pref_.load(&value) && !std::isnan(value))
      this->publish_state(value);
  }
  float get_setup_priority() const override { return setup_priority::HARDWARE; }

 protected:
  void control(float value) override {
    this->pref_.save(&value);
    this->publish_state(value);
  }

  ESPPreferenceObject pref_;
};

}  // namespace panasonic_ac
}  // namespace esphome
