"""Configure one remote by address and MiBeacon bind key."""
import re

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers import selector

from . import DOMAIN


class PTXFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            mac = user_input["address"].strip().upper().replace("-", ":")
            key = user_input["bindkey"].strip()
            if not re.fullmatch(r"(?:[0-9A-F]{2}:){5}[0-9A-F]{2}", mac):
                errors["address"] = "invalid_address"
            if not re.fullmatch(r"[a-fA-F0-9]{32}", key):
                errors["bindkey"] = "invalid_key"
            if not errors:
                await self.async_set_unique_id(mac)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=f"PTX {mac[-5:]}",
                    data={"address": mac, "bindkey": key},
                )
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({
                vol.Required("address"): str,
                vol.Required("bindkey"): selector.TextSelector(
                    selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)
                ),
            }),
            errors=errors,
        )
