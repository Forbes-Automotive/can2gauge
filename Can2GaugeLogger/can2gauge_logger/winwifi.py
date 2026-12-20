"""Joining a gauge's own WiFi (can2gauge-XXXX) from Windows, so a session can start with no clicks in Windows' own
WiFi menu. Uses the WLAN API (wlanapi.dll) to ask for a fresh scan and netsh to list networks and connect.

Everything here is a no-op off Windows (is_supported() is False).
"""

from __future__ import annotations

import ctypes
import os
import re
import subprocess
import sys
import tempfile
import time
from xml.sax.saxutils import escape

GAUGE_SSID_PREFIX = "can2gauge"
_NO_WINDOW = 0x08000000  # CREATE_NO_WINDOW: no console flashing up from the GUI


def is_supported() -> bool:
    return sys.platform == "win32"


def _netsh(*args: str, timeout: float = 15.0) -> str:
    result = subprocess.run(["netsh", "wlan", *args], capture_output=True, timeout=timeout,
                            creationflags=_NO_WINDOW if is_supported() else 0)
    for encoding in ("utf-8", "mbcs", "latin-1"):
        try:
            return result.stdout.decode(encoding)
        except (UnicodeDecodeError, LookupError):
            continue
    return result.stdout.decode("latin-1", "replace")


class _GUID(ctypes.Structure):
    _fields_ = [("Data1", ctypes.c_ulong), ("Data2", ctypes.c_ushort), ("Data3", ctypes.c_ushort),
                ("Data4", ctypes.c_ubyte * 8)]


class _InterfaceInfo(ctypes.Structure):
    _fields_ = [("InterfaceGuid", _GUID), ("strInterfaceDescription", ctypes.c_wchar * 256), ("isState", ctypes.c_uint)]


class _InterfaceList(ctypes.Structure):
    _fields_ = [("dwNumberOfItems", ctypes.c_ulong), ("dwIndex", ctypes.c_ulong), ("InterfaceInfo", _InterfaceInfo * 1)]


def request_scan() -> bool:
    """Asks every WiFi adapter for a fresh scan (Windows otherwise refreshes its list about once a minute)."""
    if not is_supported():
        return False
    try:
        wlan = ctypes.windll.wlanapi
        handle = ctypes.c_void_p()
        negotiated = ctypes.c_ulong()
        if wlan.WlanOpenHandle(2, None, ctypes.byref(negotiated), ctypes.byref(handle)) != 0:
            return False
        try:
            list_ptr = ctypes.POINTER(_InterfaceList)()
            if wlan.WlanEnumInterfaces(handle, None, ctypes.byref(list_ptr)) != 0:
                return False
            try:
                count = list_ptr.contents.dwNumberOfItems
                array = ctypes.cast(ctypes.byref(list_ptr.contents.InterfaceInfo),
                                    ctypes.POINTER(_InterfaceInfo * count)).contents
                for info in array:
                    wlan.WlanScan(handle, ctypes.byref(info.InterfaceGuid), None, None, None)
            finally:
                wlan.WlanFreeMemory(list_ptr)
        finally:
            wlan.WlanCloseHandle(handle, None)
        return True
    except Exception:
        return False


def visible_gauges() -> list[str]:
    """The can2gauge-XXXX networks Windows can see now."""
    if not is_supported():
        return []
    try:
        text = _netsh("show", "networks")
    except Exception:
        return []
    names = []
    for match in re.finditer(r"^\s*SSID\s+\d+\s*:\s*(.+?)\s*$", text, re.MULTILINE):
        name = match.group(1)
        if name.lower().startswith(GAUGE_SSID_PREFIX) and name not in names:
            names.append(name)
    return names


def connected_ssid() -> str | None:
    if not is_supported():
        return None
    try:
        text = _netsh("show", "interfaces")
    except Exception:
        return None
    match = re.search(r"^\s*SSID\s*:\s*(.+?)\s*$", text, re.MULTILINE)
    return match.group(1) if match else None


def _profile_xml(ssid: str, password: str) -> str:
    name = escape(ssid)
    if password:
        security = (f"<authEncryption><authentication>WPA2PSK</authentication><encryption>AES</encryption>"
                    f"<useOneX>false</useOneX></authEncryption><sharedKey><keyType>passPhrase</keyType>"
                    f"<protected>false</protected><keyMaterial>{escape(password)}</keyMaterial></sharedKey>")
    else:
        security = ("<authEncryption><authentication>open</authentication><encryption>none</encryption>"
                    "<useOneX>false</useOneX></authEncryption>")
    return (f'<?xml version="1.0"?><WLANProfile xmlns="http://www.microsoft.com/networking/WLAN/profile/v1">'
            f"<name>{name}</name><SSIDConfig><SSID><name>{name}</name></SSID></SSIDConfig>"
            f"<connectionType>ESS</connectionType><connectionMode>manual</connectionMode>"
            f"<MSM><security>{security}</security></MSM></WLANProfile>")


def connect(ssid: str, password: str = "", wait_s: float = 20.0) -> bool:
    """Joins the gauge's network (adds a Windows WiFi profile for it first). True once Windows says it's joined."""
    if not is_supported():
        return False
    path = os.path.join(tempfile.gettempdir(), "can2gauge_wlan_profile.xml")
    try:
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(_profile_xml(ssid, password))
        _netsh("add", "profile", f"filename={path}", "user=current")
    finally:
        try:
            os.remove(path)  # it may hold the password
        except OSError:
            pass
    _netsh("connect", f"name={ssid}", f"ssid={ssid}")
    deadline = time.monotonic() + wait_s
    while time.monotonic() < deadline:
        if connected_ssid() == ssid:
            return True
        time.sleep(0.5)
    return False
