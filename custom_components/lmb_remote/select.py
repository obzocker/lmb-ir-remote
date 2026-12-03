"""Correct the local power estimate from an observation or an automation."""
from homeassistant.components.select import SelectEntity
from homeassistant.const import EntityCategory
from homeassistant.helpers.dispatcher import async_dispatcher_connect

from .entity import handset_device


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([AssumedPower(entry)])


class AssumedPower(SelectEntity):
    _attr_has_entity_name = True
    _attr_translation_key = "assumed_power"
    _attr_entity_category = EntityCategory.CONFIG
    _attr_should_poll = False
    _attr_options = ["on", "off"]

    def __init__(self, entry):
        self.handset = entry.runtime_data
        self._attr_unique_id = f"{entry.entry_id}_assumed_power"
        self._attr_device_info = handset_device(entry)

    @property
    def current_option(self):
        return "on" if self.handset.power else "off"

    async def async_select_option(self, option: str) -> None:
        await self.handset.set_observed_power(option == "on")

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.async_on_remove(async_dispatcher_connect(
            self.hass, self.handset.power_changed, self.async_write_ha_state
        ))
