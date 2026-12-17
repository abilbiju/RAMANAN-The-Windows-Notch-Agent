"""Internet connection state (online, Wi-Fi network name or Ethernet) and the
Bluetooth devices that are connected, both read from WinRT."""

import asyncio

from .base import Poller

INTERNET_ACCESS = 3  # NetworkConnectivityLevel.INTERNET_ACCESS


class Network(Poller):
    interval = 2.0

    def setup(self):
        from winrt.windows.networking.connectivity import NetworkInformation
        self._info = NetworkInformation
        self._last = None

    def _read(self):
        profile = self._info.get_internet_connection_profile()
        if profile is None:
            return {"online": False, "kind": None, "name": ""}
        online = profile.get_network_connectivity_level() == INTERNET_ACCESS
        if profile.is_wlan_connection_profile:
            name = profile.wlan_connection_profile_details.get_connected_ssid() or profile.profile_name
            return {"online": online, "kind": "wifi", "name": name}
        return {"online": online, "kind": "ethernet", "name": profile.profile_name or "Ethernet"}

    def tick(self):
        state = self._read()
        if state != self._last:
            self._last = state
            self.bus.network.emit(state)


class Bluetooth(Poller):
    """Polls rather than using a DeviceWatcher: watchers deliver events on
    WinRT threads, and polling every few seconds is plenty for a HUD."""

    interval = 3.0

    def setup(self):
        from winrt.windows.devices.bluetooth import BluetoothConnectionStatus, BluetoothDevice, BluetoothLEDevice
        from winrt.windows.devices.enumeration import DeviceInformation
        connected = BluetoothConnectionStatus.CONNECTED
        self._selectors = [cls.get_device_selector_from_connection_status(connected)
                           for cls in (BluetoothDevice, BluetoothLEDevice)]
        self._find = DeviceInformation.find_all_async_aqs_filter
        self._loop = asyncio.new_event_loop()
        self._last = None
        self._read()  # raises here (feature unsupported) rather than every tick

    def _read(self):
        async def scan():
            names = set()
            for selector in self._selectors:
                names.update(d.name for d in await self._find(selector) if d.name)
            return sorted(names)
        return self._loop.run_until_complete(scan())

    def tick(self):
        names = self._read()
        if names != self._last:
            self._last = names
            self.bus.bluetooth.emit(names)
