"""Shared device identity and emitter availability."""
from homeassistant.components.infrared import InfraredEmitterConsumerEntity
from homeassistant.helpers.device_registry import DeviceInfo

from . import DOMAIN


def handset_device(entry) -> DeviceInfo:
    return DeviceInfo(
        identifiers={(DOMAIN, entry.entry_id)},
        name=entry.title,
        manufacturer="Light My Bricks",
        model="LMB-RC",
    )


class HandsetEntity(InfraredEmitterConsumerEntity):
    _attr_has_entity_name = True

    def __init__(self, entry):
        self.handset = entry.runtime_data
        self._infrared_emitter_entity_id = self.handset.emitter
        self._attr_device_info = handset_device(entry)
