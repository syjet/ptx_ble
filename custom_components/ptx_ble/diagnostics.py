"""Whitelist only aggregated counters for the diagnostics download."""


async def async_get_config_entry_diagnostics(hass, entry):
    return {"frames": dict(entry.runtime_data.stats)}
