"""Serialize handset presses and track the power state inferred from sent commands."""
import asyncio
from contextlib import suppress
from itertools import chain, repeat

from homeassistant.components.infrared import async_send_command
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.storage import Store

from .commands import encode


def power_store(hass, entry_id) -> Store:
    return Store(hass, 1, f"lmb_remote.{entry_id}")


class Handset:
    def __init__(self, hass, entry):
        self.hass = hass
        self.emitter = entry.data["emitter"]
        self.power_changed = f"lmb_remote_power_{entry.entry_id}"
        self.store = power_store(hass, entry.entry_id)
        self.power = True
        self.closing = asyncio.Event()
        self.lock = asyncio.Lock()

    async def load(self) -> None:
        if stored := await self.store.async_load():
            self.power = stored["power"]

    async def set_observed_power(self, power: bool) -> None:
        """Record a known physical state without transmitting a command."""
        async with self.lock:
            await self._record(power)

    async def send(self, names, context, repeats=1, delay=0.4, target_power=None):
        if not names:
            return
        async with self.lock:
            if self.power is target_power:
                return
            for index, name in enumerate(chain.from_iterable(repeat(names, repeats))):
                if index:
                    with suppress(TimeoutError):
                        await asyncio.wait_for(self.closing.wait(), delay)
                if self.closing.is_set():
                    raise HomeAssistantError(translation_domain="lmb_remote", translation_key="reloading")
                await async_send_command(self.hass, self.emitter, encode(name), context=context)
                if name == "power_toggle":
                    await self._record(not self.power)

    async def _record(self, power: bool) -> None:
        self.power = power
        async_dispatcher_send(self.hass, self.power_changed)
        await self.store.async_save({"power": power})
