"""One event entity per physical control."""
import logging
from time import monotonic

from homeassistant.components import bluetooth
from homeassistant.components.event import EventEntity
from homeassistant.core import callback
from homeassistant.helpers.device_registry import DeviceInfo

from . import DOMAIN
from .decoder import UUID, Decoder, service_data

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass, entry, async_add_entities):
    address = entry.data["address"]
    decoder = entry.runtime_data = Decoder(address, bytes.fromhex(entry.data["bindkey"]))
    controls = {name: Control(address, name) for name in (
        "button_1", "button_2", "button_3", "button_4", "dial"
    )}
    async_add_entities(controls.values())

    @callback
    def receive(info):
        raw = getattr(info, "raw", None)
        data = service_data(raw) if raw is not None else info.service_data.get(UUID)
        result = decoder.feed(bytes(data) if data else None)
        _LOGGER.debug("Scanner %s RSSI %s result %s totals %s",
                      info.source, info.rssi, result, decoder.stats)
        if result:
            control, action, direction, sequence = result
            controls[control].emit(action, direction, sequence)

    if register := getattr(bluetooth, "async_register_advertisement_callback", None):
        unsubscribe = register(hass, receive, address)
    else:
        # Older HA may replay a cached discovery when registering.
        started = monotonic()

        @callback
        def changed(info, change):
            if info.time >= started:
                receive(info)

        unsubscribe = bluetooth.async_register_callback(
            hass, changed, {"address": address, "connectable": False},
            bluetooth.BluetoothScanningMode.PASSIVE,
        )
    entry.async_on_unload(unsubscribe)


class Control(EventEntity):
    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, address, control):
        self._attr_unique_id = f"{address}_{control}"
        self._attr_translation_key = control
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, address)}, name=f"PTX {address[-5:]}",
            manufacturer="PTX", model="X6",
        )
        self._attr_event_types = ["press"]
        if control == "dial":
            self._attr_event_types += ["rotate_right", "rotate_left"]

    @callback
    def emit(self, action, direction, sequence):
        if self.hass is None:
            return
        attrs = {"counter": sequence}
        if direction is not None:
            attrs["direction"] = direction
        self._trigger_event(action, attrs)
        self.async_write_ha_state()
