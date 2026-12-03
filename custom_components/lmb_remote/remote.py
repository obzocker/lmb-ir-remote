"""Send named handset commands through the selected Home Assistant IR emitter."""
from collections.abc import Iterable
from typing import Any

from homeassistant.components.remote import RemoteEntity
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.dispatcher import async_dispatcher_connect

from . import DOMAIN
from .commands import COMMANDS
from .entity import HandsetEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([LightMyBricksRemote(entry)])


class LightMyBricksRemote(HandsetEntity, RemoteEntity):
    _attr_name = None
    _attr_assumed_state = True
    _attr_extra_state_attributes = {"commands": list(COMMANDS)}
    _unrecorded_attributes = frozenset({"commands"})

    def __init__(self, entry):
        super().__init__(entry)
        self._attr_unique_id = entry.entry_id

    @property
    def is_on(self):
        return self.handset.power

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.async_on_remove(async_dispatcher_connect(
            self.hass, self.handset.power_changed, self.async_write_ha_state
        ))

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.handset.send(["power_toggle"], self._context, target_power=True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.handset.send(["power_toggle"], self._context, target_power=False)

    async def async_toggle(self, **kwargs: Any) -> None:
        await self.handset.send(["power_toggle"], self._context)

    async def async_send_command(self, command: Iterable[str], **kwargs: Any) -> None:
        names = list(command)
        for name in names:
            if name not in COMMANDS:
                raise ServiceValidationError(
                    translation_domain=DOMAIN,
                    translation_key="unknown_command",
                    translation_placeholders={"command": name},
                )
        if kwargs.get("hold_secs"):
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="hold_unsupported")
        await self.handset.send(names, self._context, kwargs.get("num_repeats", 1), kwargs.get("delay_secs", 0.4))
