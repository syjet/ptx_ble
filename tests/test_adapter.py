"""Adapter contract test with simulated Home Assistant event and scanner APIs."""
from importlib import import_module
from pathlib import Path
import sys
from types import SimpleNamespace as NS
from unittest import IsolatedAsyncioTestCase
from unittest.mock import patch


class Event:
    hass = True

    def _trigger_event(self, action, attrs):
        assert action in self._attr_event_types
        self.last = (action, attrs)

    def async_write_ha_state(self):
        self.published.append(self.last)


class AdapterTest(IsolatedAsyncioTestCase):
    async def test_proxy_merge(self):
        callbacks, entities, unload = [], [], []
        bt = NS(async_register_advertisement_callback=lambda h, cb, addr:
                (callbacks.append(cb) or callbacks.clear))
        stubs = {
            "homeassistant": NS(),
            "homeassistant.const": NS(Platform=NS(EVENT="event")),
            "homeassistant.components": NS(bluetooth=bt),
            "homeassistant.components.event": NS(EventEntity=Event),
            "homeassistant.core": NS(callback=lambda f: f),
            "homeassistant.helpers.device_registry": NS(DeviceInfo=dict),
        }
        address = "AA:BB:CC:DD:EE:FF"
        entry = NS(data={"address": address, "bindkey": "00"*16},
                   async_on_unload=unload.append)
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "custom_components"))
        try:
            with patch.dict(sys.modules, stubs):
                adapter = import_module("ptx_ble.event")
                await adapter.async_setup_entry(None, entry, entities.extend)
        finally:
            sys.path.pop(0)
        self.assertEqual(len(entities), 5)
        for entity in entities:
            entity.published = []
        dec = entry.runtime_data
        for seq in [3, 4, 3]:
            header = bytes.fromhex("5859092c") + bytes([seq]) + dec.mac
            nonce = dec.mac + header[2:5] + bytes(3)
            ct = dec.cipher.encrypt(nonce, bytes.fromhex("0d4e00"), b"\x11")
            data = header + ct[:3] + bytes(3) + ct[3:]
            callbacks[0](NS(raw=bytes.fromhex("181695fe")+data, source="a", rssi=-80))
            callbacks[0](NS(raw=None, service_data={adapter.UUID:data}, source="b", rssi=-60))
        self.assertEqual(entities[-1].published, [
            ("rotate_left", {"counter": n, "direction": -1}) for n in (3, 4)
        ])
        self.assertEqual(dec.stats["duplicate"], 4)
        unload[0]()
        self.assertFalse(callbacks)
