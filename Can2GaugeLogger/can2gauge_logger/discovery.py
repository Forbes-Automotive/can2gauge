"""Finding a gauge: on the WiFi (its AP answers at 192.168.1.1 and c2g.local) and on the USB serial ports."""

from __future__ import annotations

import time
from dataclasses import dataclass

from .transport import HttpTransport, SerialTransport, TransportError

DEFAULT_HOSTS = ["192.168.1.1", "c2g.local"]
ESPRESSIF_VID = 0x303A  # the ESP32-S3's own USB serial (USB-Serial-JTAG, PID 0x1001)


@dataclass
class GaugeInfo:
    version: str
    uptime_s: int
    via: str        # "wifi" / "serial"
    address: str    # host or COM port


@dataclass
class SerialCandidate:
    device: str
    description: str
    is_espressif: bool


def probe_http(host: str, timeout: float = 1.5) -> tuple[HttpTransport, GaugeInfo] | None:
    """A transport and the gauge's version if a can2gauge answers at this host, else None."""
    transport = HttpTransport(host, timeout=timeout)
    try:
        status = transport.get_json("/api/status", timeout=timeout)
    except TransportError:
        transport.close()
        return None
    if not isinstance(status, dict) or "version" not in status or "signals" not in status:
        transport.close()
        return None
    transport.timeout = 4.0
    return transport, GaugeInfo(str(status.get("version")), int(status.get("uptime", 0) or 0), "wifi",
                                transport.description)


def serial_candidates() -> list[SerialCandidate]:
    """The serial ports, the ESP32-S3 ones (a gauge on USB) first."""
    try:
        from serial.tools import list_ports
    except ImportError:
        return []
    found = []
    for port in list_ports.comports():
        found.append(SerialCandidate(port.device, port.description or port.device, port.vid == ESPRESSIF_VID))
    found.sort(key=lambda c: (not c.is_espressif, c.device))
    return found


def probe_serial(port: str, timeout: float = 1.5) -> tuple[SerialTransport, GaugeInfo] | None:
    """A transport if a gauge's USB console answers PING on this port, else None."""
    try:
        transport = SerialTransport(port)
    except TransportError:
        return None
    try:
        answer = transport.ping(timeout)
    except TransportError:
        transport.close()
        return None
    if "version" not in answer:
        transport.close()
        return None
    return transport, GaugeInfo(str(answer["version"]), int(answer.get("uptime", 0) or 0), "serial", port)


def restart_over_usb(port: str) -> None:
    """Restarts the ESP32-S3 through its USB serial's reset line (as esptool does, but not into the bootloader).

    The gauge's USB console only starts when a PC is on the port at boot, so a gauge that booted in the car with the
    laptop plugged in later has none. After this restart it boots with the PC there and the console starts. The COM
    port disappears for a few seconds while the chip restarts.
    """
    import serial

    port_obj = serial.Serial()
    port_obj.port = port
    port_obj.dtr = False
    port_obj.rts = False
    port_obj.open()
    try:
        port_obj.dtr = False   # IO0 high: boot the firmware, not the download mode
        port_obj.rts = True    # EN low: hold the chip in reset
        time.sleep(0.2)
        port_obj.rts = False   # release: the gauge boots
        time.sleep(0.1)
    finally:
        try:
            port_obj.close()
        except Exception:
            pass
