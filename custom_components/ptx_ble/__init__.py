"""PTX BLE remote."""
from homeassistant.const import Platform

DOMAIN = "ptx_ble"
PLATFORMS = [Platform.EVENT]


async def async_setup_entry(hass, entry):
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
