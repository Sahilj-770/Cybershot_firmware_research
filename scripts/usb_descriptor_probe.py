"""Read-only Windows USB Hub & HID descriptor probe for Sony DSC-W730 Stage 2/3."""

from __future__ import annotations

import ctypes
from ctypes import wintypes
import json
from pathlib import Path
import struct
import sys

kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
setupapi = ctypes.WinDLL("setupapi", use_last_error=True)

DIGCF_PRESENT = 0x02
DIGCF_DEVICEINTERFACE = 0x10
GENERIC_READ = 0x80000000
FILE_SHARE_READ = 0x01
FILE_SHARE_WRITE = 0x02
OPEN_EXISTING = 0x03
INVALID_HANDLE_VALUE = wintypes.HANDLE(-1).value

# Standard Windows USB Hub read-only IOCTLs (METHOD_BUFFERED, FILE_ANY_ACCESS)
IOCTL_USB_GET_NODE_INFORMATION = 0x00220408
IOCTL_USB_GET_DESCRIPTOR_FROM_NODE_CONNECTION = 0x00220410
IOCTL_USB_GET_NODE_CONNECTION_INFORMATION_EX = 0x00220448

USB_DEVICE_DESCRIPTOR_TYPE = 0x01
USB_CONFIGURATION_DESCRIPTOR_TYPE = 0x02
USB_STRING_DESCRIPTOR_TYPE = 0x03

GUID_DEVINTERFACE_USB_HUB = ctypes.c_buffer(
    bytes.fromhex("B8188AF114A52D49BD8293901E56C3D0")
)  # {F18A0E88-C30C-11D0-8815-00A0C906BED8} constructed properly below


class GUID(ctypes.Structure):
    _fields_ = [
        ("Data1", wintypes.DWORD),
        ("Data2", wintypes.WORD),
        ("Data3", wintypes.WORD),
        ("Data4", ctypes.c_ubyte * 8),
    ]


# {F18A0E88-C30C-11D0-8815-00A0C906BED8}
HUB_GUID = GUID(0xF18A0E88, 0xC30C, 0x11D0, (ctypes.c_ubyte * 8)(0x88, 0x15, 0x00, 0xA0, 0xC9, 0x06, 0xBE, 0xD8))


class SP_DEVICE_INTERFACE_DATA(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.DWORD),
        ("InterfaceClassGuid", GUID),
        ("Flags", wintypes.DWORD),
        ("Reserved", ctypes.POINTER(ctypes.c_ulong)),
    ]


class USB_DEVICE_DESCRIPTOR(ctypes.Structure):
    _pack_ = 1
    _fields_ = [
        ("bLength", ctypes.c_ubyte),
        ("bDescriptorType", ctypes.c_ubyte),
        ("bcdUSB", ctypes.c_uint16),
        ("bDeviceClass", ctypes.c_ubyte),
        ("bDeviceSubClass", ctypes.c_ubyte),
        ("bDeviceProtocol", ctypes.c_ubyte),
        ("bMaxPacketSize0", ctypes.c_ubyte),
        ("idVendor", ctypes.c_uint16),
        ("idProduct", ctypes.c_uint16),
        ("bcdDevice", ctypes.c_uint16),
        ("iManufacturer", ctypes.c_ubyte),
        ("iProduct", ctypes.c_ubyte),
        ("iSerialNumber", ctypes.c_ubyte),
        ("bNumConfigurations", ctypes.c_ubyte),
    ]


class USB_ENDPOINT_DESCRIPTOR(ctypes.Structure):
    _pack_ = 1
    _fields_ = [
        ("bLength", ctypes.c_ubyte),
        ("bDescriptorType", ctypes.c_ubyte),
        ("bEndpointAddress", ctypes.c_ubyte),
        ("bmAttributes", ctypes.c_ubyte),
        ("wMaxPacketSize", ctypes.c_uint16),
        ("bInterval", ctypes.c_ubyte),
    ]


class USB_PIPE_INFO(ctypes.Structure):
    _pack_ = 1
    _fields_ = [
        ("EndpointDescriptor", USB_ENDPOINT_DESCRIPTOR),
        ("ScheduleOffset", ctypes.c_uint32),
    ]


class USB_NODE_CONNECTION_INFORMATION_EX(ctypes.Structure):
    _pack_ = 1
    _fields_ = [
        ("ConnectionIndex", ctypes.c_uint32),
        ("DeviceDescriptor", USB_DEVICE_DESCRIPTOR),
        ("CurrentConfigurationValue", ctypes.c_ubyte),
        ("Speed", ctypes.c_ubyte),
        ("DeviceIsHub", ctypes.c_ubyte),
        ("DeviceAddress", ctypes.c_uint16),
        ("NumberOfOpenPipes", ctypes.c_uint32),
        ("ConnectionStatus", ctypes.c_uint32),
        ("PipeList", USB_PIPE_INFO * 32),
    ]


class USB_DESCRIPTOR_REQUEST(ctypes.Structure):
    _pack_ = 1
    _fields_ = [
        ("ConnectionIndex", ctypes.c_uint32),
        ("bmRequest", ctypes.c_ubyte),
        ("bRequest", ctypes.c_ubyte),
        ("wValue", ctypes.c_uint16),
        ("wIndex", ctypes.c_uint16),
        ("wLength", ctypes.c_uint16),
        ("Data", ctypes.c_ubyte * 4096),
    ]


setupapi.SetupDiGetClassDevsW.restype = wintypes.HANDLE
setupapi.SetupDiGetClassDevsW.argtypes = [ctypes.POINTER(GUID), wintypes.LPCWSTR, wintypes.HWND, wintypes.DWORD]
setupapi.SetupDiEnumDeviceInterfaces.restype = wintypes.BOOL
setupapi.SetupDiEnumDeviceInterfaces.argtypes = [wintypes.HANDLE, ctypes.c_void_p, ctypes.POINTER(GUID), wintypes.DWORD, ctypes.POINTER(SP_DEVICE_INTERFACE_DATA)]
setupapi.SetupDiGetDeviceInterfaceDetailW.restype = wintypes.BOOL
setupapi.SetupDiGetDeviceInterfaceDetailW.argtypes = [wintypes.HANDLE, ctypes.POINTER(SP_DEVICE_INTERFACE_DATA), ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD), ctypes.c_void_p]
setupapi.SetupDiDestroyDeviceInfoList.argtypes = [wintypes.HANDLE]

kernel32.CreateFileW.restype = wintypes.HANDLE
kernel32.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
kernel32.DeviceIoControl.restype = wintypes.BOOL
kernel32.DeviceIoControl.argtypes = [wintypes.HANDLE, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD), ctypes.c_void_p]
kernel32.CloseHandle.argtypes = [wintypes.HANDLE]


def enum_usb_hub_paths() -> list[str]:
    hset = setupapi.SetupDiGetClassDevsW(ctypes.byref(HUB_GUID), None, None, DIGCF_PRESENT | DIGCF_DEVICEINTERFACE)
    if hset == INVALID_HANDLE_VALUE:
        raise OSError(ctypes.get_last_error(), "SetupDiGetClassDevsW failed")
    paths: list[str] = []
    try:
        idx = 0
        iface = SP_DEVICE_INTERFACE_DATA()
        iface.cbSize = ctypes.sizeof(SP_DEVICE_INTERFACE_DATA)
        while setupapi.SetupDiEnumDeviceInterfaces(hset, None, ctypes.byref(HUB_GUID), idx, ctypes.byref(iface)):
            req_size = wintypes.DWORD(0)
            setupapi.SetupDiGetDeviceInterfaceDetailW(hset, ctypes.byref(iface), None, 0, ctypes.byref(req_size), None)
            buf = ctypes.create_string_buffer(req_size.value)
            # SP_DEVICE_INTERFACE_DETAIL_DATA_W: DWORD cbSize (8 on 64-bit) + WCHAR DevicePath[]
            ctypes.memmove(buf, struct.pack("<I", 8 if ctypes.sizeof(ctypes.c_void_p) == 8 else 6), 4)
            if setupapi.SetupDiGetDeviceInterfaceDetailW(hset, ctypes.byref(iface), buf, req_size.value, ctypes.byref(req_size), None):
                paths.append(ctypes.wstring_at(ctypes.addressof(buf) + 4))
            idx += 1
    finally:
        setupapi.SetupDiDestroyDeviceInfoList(hset)
    return paths


def get_descriptor(hub_handle: int, port: int, desc_type: int, desc_index: int, lang_id: int = 0) -> bytes | None:
    req = USB_DESCRIPTOR_REQUEST()
    req.ConnectionIndex = port
    req.wValue = (desc_type << 8) | (desc_index & 0xFF)
    req.wIndex = lang_id
    req.wLength = 4096
    returned = wintypes.DWORD(0)
    ok = kernel32.DeviceIoControl(
        hub_handle,
        IOCTL_USB_GET_DESCRIPTOR_FROM_NODE_CONNECTION,
        ctypes.byref(req),
        ctypes.sizeof(req),
        ctypes.byref(req),
        ctypes.sizeof(req),
        ctypes.byref(returned),
        None,
    )
    if not ok or returned.value <= 12:
        return None
    payload_len = returned.value - 12
    return bytes(req.Data[:payload_len])


def decode_string_descriptor(raw: bytes | None) -> str | None:
    if not raw or len(raw) < 2 or raw[1] != USB_STRING_DESCRIPTOR_TYPE:
        return None
    return raw[2 : raw[0]].decode("utf-16le", errors="replace")


def parse_config_descriptors(raw: bytes) -> dict:
    """Parse standard USB configuration, interface, HID, and endpoint descriptors."""
    pos = 0
    config_info: dict = {"raw_hex": raw.hex(), "interfaces": []}
    current_iface: dict | None = None
    while pos + 2 <= len(raw):
        b_len = raw[pos]
        b_type = raw[pos + 1]
        if b_len == 0 or pos + b_len > len(raw):
            break
        chunk = raw[pos : pos + b_len]
        if b_type == 0x02 and b_len >= 9:
            _, _, total_len, num_ifaces, cfg_val, i_cfg, bm_attr, max_pwr = struct.unpack("<BBHBBBBB", chunk[:9])
            config_info.update({
                "wTotalLength": total_len,
                "bNumInterfaces": num_ifaces,
                "bConfigurationValue": cfg_val,
                "bmAttributes": f"0x{bm_attr:02x}",
                "bMaxPower_mA": max_pwr * 2,
            })
        elif b_type == 0x04 and b_len >= 9:
            _, _, if_num, alt, num_ep, cls, sub, proto, i_if = struct.unpack("<BBBBBBBBB", chunk[:9])
            current_iface = {
                "bInterfaceNumber": if_num,
                "bAlternateSetting": alt,
                "bNumEndpoints": num_ep,
                "bInterfaceClass": f"0x{cls:02x}",
                "bInterfaceSubClass": f"0x{sub:02x}",
                "bInterfaceProtocol": f"0x{proto:02x}",
                "iInterface": i_if,
                "hid_descriptors": [],
                "endpoints": [],
                "extra_descriptors": [],
            }
            config_info["interfaces"].append(current_iface)
        elif b_type == 0x21 and b_len >= 9 and current_iface is not None:
            bcd_hid, country, num_desc, rpt_type, rpt_len = struct.unpack("<HBBBH", chunk[2:9])
            current_iface["hid_descriptors"].append({
                "bcdHID": f"0x{bcd_hid:04x}",
                "bCountryCode": country,
                "bNumDescriptors": num_desc,
                "bReportDescriptorType": f"0x{rpt_type:02x}",
                "wReportDescriptorLength": rpt_len,
            })
        elif b_type == 0x05 and b_len >= 7 and current_iface is not None:
            ep_addr, bm_attr, max_pkt, interval = struct.unpack("<BBHB", chunk[2:7])
            current_iface["endpoints"].append({
                "bEndpointAddress": f"0x{ep_addr:02x}",
                "direction": "IN" if (ep_addr & 0x80) else "OUT",
                "bmAttributes": f"0x{bm_attr:02x}",
                "transfer_type": {0: "Control", 1: "Isochronous", 2: "Bulk", 3: "Interrupt"}[bm_attr & 0x03],
                "wMaxPacketSize": max_pkt,
                "bInterval": interval,
            })
        elif current_iface is not None:
            current_iface["extra_descriptors"].append({"bDescriptorType": f"0x{b_type:02x}", "hex": chunk.hex()})
        pos += b_len
    return config_info


def scan_sony_usb(target_vid: int = 0x054C) -> list[dict]:
    speed_names = {0: "Low", 1: "Full", 2: "High", 3: "Super"}
    results: list[dict] = []
    for hub_path in enum_usb_hub_paths():
        handle = kernel32.CreateFileW(hub_path, 0, FILE_SHARE_READ | FILE_SHARE_WRITE, None, OPEN_EXISTING, 0, None)
        if handle == INVALID_HANDLE_VALUE:
            continue
        try:
            node_info = ctypes.create_string_buffer(128)
            returned = wintypes.DWORD(0)
            if not kernel32.DeviceIoControl(handle, IOCTL_USB_GET_NODE_INFORMATION, node_info, 128, node_info, 128, ctypes.byref(returned), None):
                continue
            num_ports = node_info[6] if isinstance(node_info[6], int) else ord(node_info[6])
            for port in range(1, num_ports + 1):
                conn = USB_NODE_CONNECTION_INFORMATION_EX()
                conn.ConnectionIndex = port
                if not kernel32.DeviceIoControl(handle, IOCTL_USB_GET_NODE_CONNECTION_INFORMATION_EX, ctypes.byref(conn), ctypes.sizeof(conn), ctypes.byref(conn), ctypes.sizeof(conn), ctypes.byref(returned), None):
                    continue
                if conn.ConnectionStatus != 1 or conn.DeviceDescriptor.idVendor != target_vid:
                    continue
                dd = conn.DeviceDescriptor
                lang = 0x0409
                lang_raw = get_descriptor(handle, port, USB_STRING_DESCRIPTOR_TYPE, 0, 0)
                if lang_raw and len(lang_raw) >= 4:
                    lang = struct.unpack("<H", lang_raw[2:4])[0]
                cfg_raw = get_descriptor(handle, port, USB_CONFIGURATION_DESCRIPTOR_TYPE, 0, 0)
                entry = {
                    "hub_path": hub_path,
                    "port": port,
                    "speed": speed_names.get(conn.Speed, f"Unknown({conn.Speed})"),
                    "device_address": conn.DeviceAddress,
                    "current_configuration_value": conn.CurrentConfigurationValue,
                    "device_descriptor": {
                        "bcdUSB": f"0x{dd.bcdUSB:04x}",
                        "bDeviceClass": f"0x{dd.bDeviceClass:02x}",
                        "bDeviceSubClass": f"0x{dd.bDeviceSubClass:02x}",
                        "bDeviceProtocol": f"0x{dd.bDeviceProtocol:02x}",
                        "bMaxPacketSize0": dd.bMaxPacketSize0,
                        "idVendor": f"0x{dd.idVendor:04x}",
                        "idProduct": f"0x{dd.idProduct:04x}",
                        "bcdDevice": f"0x{dd.bcdDevice:04x}",
                        "bNumConfigurations": dd.bNumConfigurations,
                    },
                    "strings": {
                        "lang_id": f"0x{lang:04x}",
                        "iManufacturer": decode_string_descriptor(get_descriptor(handle, port, USB_STRING_DESCRIPTOR_TYPE, dd.iManufacturer, lang)) if dd.iManufacturer else None,
                        "iProduct": decode_string_descriptor(get_descriptor(handle, port, USB_STRING_DESCRIPTOR_TYPE, dd.iProduct, lang)) if dd.iProduct else None,
                        "iSerialNumber": decode_string_descriptor(get_descriptor(handle, port, USB_STRING_DESCRIPTOR_TYPE, dd.iSerialNumber, lang)) if dd.iSerialNumber else None,
                    },
                    "configuration_0": parse_config_descriptors(cfg_raw) if cfg_raw else None,
                }
                results.append(entry)
        finally:
            kernel32.CloseHandle(handle)
    return results


def _self_test() -> None:
    sample_cfg = bytes.fromhex("0902220001010080fa09040000010300000009211101000122220007058103400001")
    parsed = parse_config_descriptors(sample_cfg)
    assert parsed["bMaxPower_mA"] == 500
    assert parsed["interfaces"][0]["bInterfaceClass"] == "0x03"
    assert parsed["interfaces"][0]["hid_descriptors"][0]["wReportDescriptorLength"] == 34
    assert parsed["interfaces"][0]["endpoints"][0]["transfer_type"] == "Interrupt"


if __name__ == "__main__":
    _self_test()
    if "--test" in sys.argv:
        print("self-test passed")
        sys.exit(0)
    data = scan_sony_usb()
    payload = json.dumps(data, indent=2) + "\n"
    if "--out" in sys.argv:
        idx = sys.argv.index("--out")
        out_path = Path(sys.argv[idx + 1])
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(payload, encoding="utf-8")
        print(f"Wrote {out_path} ({len(data)} device(s))")
    else:
        print(payload, end="")
