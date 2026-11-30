"""Strictly read-only Stage 5 Windows Storage / SCSI property & FAT VBR analyzer.

Queries Windows IOCTL_STORAGE_QUERY_PROPERTY (StorageDeviceProperty, cached SCSI inquiry),
IOCTL_DISK_GET_LENGTH_INFO, IOCTL_DISK_GET_DRIVE_GEOMETRY_EX on PhysicalDrive handles (access=0),
and reads ONLY Sector 0 (512-byte FAT Boot Sector / BPB) from specified volume paths (GENERIC_READ).
Never writes to disks or reads DCIM user data clusters.
"""

from __future__ import annotations

import argparse
import ctypes
from ctypes import wintypes
import hashlib
import json
import struct
import subprocess
import sys
from pathlib import Path
from typing import Any

GENERIC_READ = 0x80000000
FILE_SHARE_READ = 0x00000001
FILE_SHARE_WRITE = 0x00000002
OPEN_EXISTING = 3
INVALID_HANDLE = wintypes.HANDLE(-1).value

IOCTL_STORAGE_QUERY_PROPERTY = 0x002D1400
IOCTL_DISK_GET_DRIVE_GEOMETRY_EX = 0x000700A0
IOCTL_DISK_GET_LENGTH_INFO = 0x0007405C

BUS_TYPES = {
    0x00: "Unknown",
    0x01: "Scsi",
    0x03: "Ata",
    0x07: "Usb",
    0x0B: "Sata",
    0x0C: "Sd",
    0x0D: "Mmc",
}


def _cstr(buf: bytes, offset: int) -> str:
    if not offset or offset >= len(buf):
        return ""
    end = buf.find(b"\x00", offset)
    raw = buf[offset:] if end == -1 else buf[offset:end]
    return raw.decode("ascii", errors="replace").strip()


def parse_storage_device_descriptor(buf: bytes) -> dict[str, Any]:
    if len(buf) < 36:
        raise ValueError(f"Descriptor too short: {len(buf)} bytes")
    ver, size, dev_type, mod, rem, queue, vid_off, pid_off, rev_off, sn_off, bus, raw_len = struct.unpack_from(
        "<IIBBBBIIIIII", buf, 0
    )
    raw_props = buf[36 : 36 + raw_len]
    return {
        "version": ver,
        "size": size,
        "scsi_device_type": dev_type,
        "device_type_modifier": mod,
        "removable_media": bool(rem),
        "command_queueing": bool(queue),
        "vendor_id": _cstr(buf, vid_off),
        "product_id": _cstr(buf, pid_off),
        "product_revision": _cstr(buf, rev_off),
        "serial_number": _cstr(buf, sn_off),
        "bus_type": BUS_TYPES.get(bus, f"0x{bus:02x}"),
        "raw_properties_length": raw_len,
        "raw_properties_hex": raw_props.hex(),
        "raw_properties_ascii": "".join(chr(b) if 32 <= b < 127 else "." for b in raw_props),
    }


def parse_fat_vbr(sec: bytes) -> dict[str, Any]:
    """Parse 512-byte FAT12/FAT16/FAT32 Volume Boot Record without interpreting file data."""
    if len(sec) < 512:
        raise ValueError(f"Expected 512-byte sector, got {len(sec)}")
    jmp = sec[0:3]
    oem = sec[3:11].decode("ascii", errors="replace")
    bps, spc, rsvd, nfats, root_ent, tot16, media, fat16_sz, spt, heads, hidden, tot32 = struct.unpack_from(
        "<HBHBHHBHHHII", sec, 11
    )
    is_fat32 = fat16_sz == 0 and tot32 != 0
    if is_fat32:
        fat32_sz, ext_flags, fs_ver, root_clus, fs_info, bk_boot = struct.unpack_from("<IHHIHH", sec, 36)
        vol_id, label, fstype = struct.unpack_from("<I11s8s", sec, 67)
        boot_off = 90
        extra = {
            "sectors_per_fat": fat32_sz,
            "root_cluster": root_clus,
            "fs_info_sector": fs_info,
            "backup_boot_sector": bk_boot,
        }
    else:
        drv, rsvd1, boot_sig, vol_id, label, fstype = struct.unpack_from("<BBBI11s8s", sec, 36)
        boot_off = 62
        extra = {"sectors_per_fat": fat16_sz, "drive_number": f"0x{drv:02x}", "ext_boot_sig": f"0x{boot_sig:02x}"}

    boot_code = sec[boot_off:510]
    sig = struct.unpack_from("<H", sec, 510)[0]
    return {
        "jump_boot_hex": jmp.hex(),
        "oem_name": oem,
        "bytes_per_sector": bps,
        "sectors_per_cluster": spc,
        "reserved_sectors": rsvd,
        "num_fats": nfats,
        "root_entries": root_ent,
        "total_sectors": tot32 if tot16 == 0 else tot16,
        "media_descriptor": f"0x{media:02x}",
        "sectors_per_track": spt,
        "num_heads": heads,
        "hidden_sectors": hidden,
        "volume_serial": f"0x{vol_id:08X}",
        "volume_label": label.decode("ascii", errors="replace").rstrip(),
        "fs_type": fstype.decode("ascii", errors="replace").rstrip(),
        "boot_signature": f"0x{sig:04X}",
        "boot_code_non_zero_bytes": sum(1 for b in boot_code if b != 0),
        "boot_code_sha256": hashlib.sha256(boot_code).hexdigest().upper(),
        **extra,
    }


def _open_device(path: str, access: int):
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.CreateFileW.restype = wintypes.HANDLE
    k32.CreateFileW.argtypes = [
        wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p,
        wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE,
    ]
    h = k32.CreateFileW(path, access, FILE_SHARE_READ | FILE_SHARE_WRITE, None, OPEN_EXISTING, 0, None)
    if h == INVALID_HANDLE or h == 0:
        raise ctypes.WinError(ctypes.get_last_error())
    return k32, h


def _ioctl(k32, h, code: int, in_bytes: bytes, out_size: int) -> bytes:
    in_buf = (ctypes.c_ubyte * len(in_bytes)).from_buffer_copy(in_bytes) if in_bytes else None
    out_buf = (ctypes.c_ubyte * out_size)()
    returned = wintypes.DWORD(0)
    ok = k32.DeviceIoControl(
        wintypes.HANDLE(h), code,
        in_buf, len(in_bytes),
        out_buf, out_size,
        ctypes.byref(returned), None,
    )
    if not ok:
        raise ctypes.WinError(ctypes.get_last_error())
    return bytes(out_buf[: returned.value])


def probe_physical_drive(path: str) -> dict[str, Any]:
    k32, h = _open_device(path, 0)
    try:
        # PropertyId=0 (StorageDeviceProperty), QueryType=0 (Standard)
        dev_raw = _ioctl(k32, h, IOCTL_STORAGE_QUERY_PROPERTY, struct.pack("<III", 0, 0, 0), 1024)
        geom_raw = _ioctl(k32, h, IOCTL_DISK_GET_DRIVE_GEOMETRY_EX, b"", 128)
        cyl, media, tpc, spt, bps, disk_sz = struct.unpack_from("<qIIIIq", geom_raw, 0)
        seek_penalty = None
        try:
            sp_raw = _ioctl(k32, h, IOCTL_STORAGE_QUERY_PROPERTY, struct.pack("<III", 7, 0, 0), 32)
            if len(sp_raw) >= 12:
                seek_penalty = bool(sp_raw[8])
        except OSError:
            pass
        return {
            "device": path,
            "geometry_ex": {
                "cylinders": cyl,
                "media_type": media,
                "tracks_per_cylinder": tpc,
                "sectors_per_track": spt,
                "bytes_per_sector": bps,
                "disk_size": disk_sz,
            },
            "incurs_seek_penalty": seek_penalty,
            "storage_device_descriptor": parse_storage_device_descriptor(dev_raw),
        }
    finally:
        k32.CloseHandle(wintypes.HANDLE(h))


def probe_volume_vbr(drive_letter: str) -> dict[str, Any]:
    vol_path = f"\\\\.\\{drive_letter.rstrip(':\\')}:"
    k32, h = _open_device(vol_path, GENERIC_READ)
    try:
        len_raw = _ioctl(k32, h, IOCTL_DISK_GET_LENGTH_INFO, b"", 8)
        buf = (ctypes.c_ubyte * 512)()
        read_bytes = wintypes.DWORD(0)
        ok = k32.ReadFile(wintypes.HANDLE(h), buf, 512, ctypes.byref(read_bytes), None)
        if not ok:
            raise ctypes.WinError(ctypes.get_last_error())
        vbr = bytes(buf[: read_bytes.value])
        return {
            "volume": vol_path,
            "volume_length_bytes": struct.unpack_from("<q", len_raw, 0)[0],
            "vbr_parsed": parse_fat_vbr(vbr),
            "vbr_sha256": hashlib.sha256(vbr).hexdigest().upper(),
        }
    finally:
        k32.CloseHandle(wintypes.HANDLE(h))


def find_sony_drives_and_volumes() -> tuple[list[str], list[str]]:
    ps = (
        "Get-CimInstance Win32_DiskDrive | Where-Object { $_.PNPDeviceID -match '054C|SONY' } | "
        "Sort-Object Index | Select-Object -ExpandProperty DeviceID"
    )
    drives = subprocess.check_output(["powershell", "-NoProfile", "-Command", ps], text=True).splitlines()
    ps_vols = (
        "Get-CimInstance Win32_DiskDrive | Where-Object { $_.PNPDeviceID -match '054C|SONY' } | "
        "ForEach-Object { Get-CimAssociatedInstance $_ -ResultClassName Win32_DiskPartition } | "
        "ForEach-Object { Get-CimAssociatedInstance $_ -ResultClassName Win32_LogicalDisk } | "
        "Sort-Object DeviceID | Select-Object -ExpandProperty DeviceID"
    )
    vols = subprocess.check_output(["powershell", "-NoProfile", "-Command", ps_vols], text=True).splitlines()
    return [d.strip() for d in drives if d.strip()], [v.strip() for v in vols if v.strip()]


def run_self_test() -> None:
    # Synthetic STORAGE_DEVICE_DESCRIPTOR
    strings = b"Sony\x00DSC\x001.00\x00TESTSERIAL00\x00"
    raw = b"\x00\x01\x02\x03"
    hdr = struct.pack("<IIBBBBIIIIII", 40, 36 + len(raw) + len(strings), 0, 0, 1, 0,
                      36 + len(raw), 36 + len(raw) + 5, 36 + len(raw) + 9, 36 + len(raw) + 14, 7, len(raw))
    desc = parse_storage_device_descriptor(hdr + raw + strings)
    assert desc["vendor_id"] == "Sony" and desc["product_id"] == "DSC" and desc["bus_type"] == "Usb"

    # Synthetic 512-byte FAT16 VBR
    sec = bytearray(512)
    sec[0:3] = b"\xeb\x3c\x90"
    sec[3:11] = b"TEST_OEM"
    struct.pack_into("<HBHBHHBHHHII", sec, 11, 512, 16, 1, 2, 512, 56736, 0xF8, 16, 63, 255, 0, 0)
    struct.pack_into("<BBBI11s8s", sec, 36, 0x80, 0, 0x29, 0x12345678, b"PMHOME     ", b"FAT16   ")
    sec[510:512] = b"\x55\xaa"
    vbr = parse_fat_vbr(bytes(sec))
    assert vbr["oem_name"] == "TEST_OEM" and vbr["volume_label"] == "PMHOME" and vbr["boot_signature"] == "0xAA55"
    print("self-test passed")


def main() -> int:
    ap = argparse.ArgumentParser(description="Read-only Sony MSC storage property and FAT VBR analyzer.")
    ap.add_argument("--out", help="Optional UTF-8 JSON output file.")
    ap.add_argument("--test", action="store_true", help="Run self-test and exit.")
    args = ap.parse_args()

    if args.test:
        run_self_test()
        return 0

    drives, vols = find_sony_drives_and_volumes()
    report = {
        "physical_drives": [probe_physical_drive(d) for d in drives],
        "volumes": [probe_volume_vbr(v) for v in vols],
    }
    text = json.dumps(report, indent=2)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
        print(f"Wrote {args.out} ({len(drives)} drive(s), {len(vols)} volume(s))")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
