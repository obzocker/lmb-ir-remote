"""Light My Bricks IR handset."""
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .controller import Handset, power_store

DOMAIN = "lmb_remote"
PLATFORMS = [Platform.REMOTE, Platform.BUTTON, Platform.SELECT]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    handset = Handset(hass, entry)
    await handset.load()
    entry.runtime_data = handset
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    handset = entry.runtime_data
    handset.closing.set()
    try:
        await hass.config_entries.async_unload_platforms_or_raise(entry, PLATFORMS)
    except Exception:
        handset.closing.clear()
        raise
    async with handset.lock:
        pass


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await power_store(hass, entry.entry_id).async_remove()
