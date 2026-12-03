"""Expose the physical handset keys on the Home Assistant device page."""
from homeassistant.components.button import ButtonEntity

from .commands import COMMANDS
from .entity import HandsetEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(HandsetButton(entry, name) for name in COMMANDS)


class HandsetButton(HandsetEntity, ButtonEntity):
    def __init__(self, entry, name):
        super().__init__(entry)
        self.command = name
        self._attr_unique_id = f"{entry.entry_id}_{name}"
        self._attr_translation_key = name

    async def async_press(self):
        await self.handset.send([self.command], self._context)
