# Stage 3/5 PTP/MTP Protocol Report — Sony Cyber-shot DSC-W730

**Evidence basis:** [usb_054c_078c_ptp.json](../evidence/usb/usb_054c_078c_ptp.json) (`EV-014`), [wpd_054c_078c_ptp.json](../evidence/usb/wpd_054c_078c_ptp.json) (`EV-015`), collected strictly read-only via [usb_descriptor_probe.py](../scripts/usb_descriptor_probe.py) and [wpd_ptp_probe.ps1](../scripts/wpd_ptp_probe.ps1).

## 1. USB Enumeration Summary (`CONFIRMED`)
- **Identity:** `VID 0x054C` / `PID 0x078C`, `bcdDevice 0x0100`, USB 2.0 **High Speed** (`480 Mbps`), `iManufacturer="Sony"`, `iProduct="DSC-W730"`, `iSerialNumber="<USB_SERIAL_REDACTED>"`, `bMaxPower = 500 mA`.
- **Interface 0 (`0x06/0x01/0x01` Still Image / PTP):** `39`-byte config descriptor (`raw_hex`: `0902270001010080fa0904000003060101000705810200020a0705020200020a07058303400009`).
- **Endpoints:** `0x81` Bulk IN (`512 B`, `bInterval=10`), `0x02` Bulk OUT (`512 B`, `bInterval=10`), `0x83` Interrupt IN (`64 B`, `bInterval=9`). *(Note: Mass Storage `054C:0704` shares identical `0x81`/`0x02`/`0x83` addresses with `bInterval=8` on `0x83`.)*
- **Storage Exposure Difference vs. Mass Storage:** In `PTP/MTP` mode (`054C:078C`), the camera exposes **only** `s30001` (`SID-{30001,,3939500032}`, `Removable storage`, `DCF`, SD card stills). Both the ~27.7 MiB internal NAND (`F:\`) and the ~20 MB `PMHOME` partition (`G:\`) visible under Mass Storage `054C:0704` are suppressed.

## 2. Raw PTP `GetDeviceInfo (0x1001)` Contract (`CONFIRMED`)
Issuing standard ISO 15740 `0x1001` (`GetDeviceInfo`, response `0x2001 OK`) via Windows `WUDFWpdMtp` returned a `227`-byte dataset containing:

| Field | Observed Value | Classification / Significance |
|---|---|---|
| `StandardVersion` | `100` (`PTP 1.00`) | `CONFIRMED` |
| `VendorExtensionID` | `0x00000006` (Microsoft MTP) | `CONFIRMED` |
| `VendorExtensionVersion` | `96` (`MTP 0.96`) | `CONFIRMED` (reported by WPD as `MTP: 0.96`) |
| `VendorExtensionDesc` | `"FUJITSU PTP Extensions"` | `CONFIRMED` — direct runtime fingerprint of Fujitsu Milbeaut PTP firmware SDK |
| `FunctionalMode` | `0x0000` (Standard) | `CONFIRMED` |
| `Manufacturer` | `"customer"` | `CONFIRMED` — uncustomized Fujitsu Milbeaut SDK placeholder |
| `Model` | `"Sony Digital Still Camera"` | `CONFIRMED` |
| `DeviceVersion` | `"1.0"` | `CONFIRMED` |
| `SerialNumber` | `"0123456789  "` | `CONFIRMED` — placeholder string in PTP dataset (USB `iSerialNumber` holds real device serial) |
| `CaptureFormats` | `[]` (Empty) | `CONFIRMED` — host-initiated capture disabled in PTP descriptor |
| `ImageFormats` | `["0x3801"]` (`EXIF/JPEG`) | `CONFIRMED` — matches Sony's documentation that MP4 is excluded in PTP/MTP |
| `EventsSupported` | `["0x4004", "0x4005"]` | `CONFIRMED` (`StoreAdded` / `StoreRemoved`) |
| `DevicePropertiesSupported` | `["0xD407"]` (`PerceivedDeviceType = 1`) | `CONFIRMED` — zero ISO/shutter/aperture/WB PTP properties (`0x50xx`) |

### Supported Operations (`17` Total)
- **Standard PTP Read/Session (`13`):** `0x1001` (`GetDeviceInfo`), `0x1002` (`OpenSession`), `0x1003` (`CloseSession`), `0x1004` (`GetStorageIDs`), `0x1005` (`GetStorageInfo`), `0x1006` (`GetNumObjects`), `0x1007` (`GetObjectHandles`), `0x1008` (`GetObjectInfo`), `0x1009` (`GetObject`), `0x100A` (`GetThumb`), `0x1014` (`GetDevicePropDesc`), `0x1015` (`GetDevicePropValue`), `0x101B` (`GetPartialObject`).
- **MTP `0.96` Object Property Read (`4`):** `0x9801` (`GetObjectPropsSupported`), `0x9802` (`GetObjectPropDesc`), `0x9803` (`GetObjectPropValue`), `0x9805` (`GetObjectPropList`).
- **Vendor Operations Reported by `WPD_COMMAND_MTP_EXT_GET_SUPPORTED_VENDOR_OPCODES`:** `[]` (empty).

## 3. Security & Capability Conclusions
- **`Sony-PMCA-RE` PTP/MTP Service Stack (`DISPROVEN` for standard PTP):** Sony Alpha/NEX/RX `0x9201`–`0x9209` updater/PMCA/control opcodes are completely absent from `OperationsSupported`.
- **PTP Tethering / LiveView / Remote Shutter (`DISPROVEN` in user PTP mode):** Absent `0x100E` (`InitiateCapture`), empty `CaptureFormats`, and absent `0x50xx` camera device properties confirm firmware restricts standard PTP (`054C:078C`) strictly to read-only SD JPEG transfer.
- **Open Protocol Question (`UNKNOWN`):** Whether the separate Mass Storage PID (`054C:0704`) exposes vendor SCSI commands behind factory authentication (analogous to Cyber-shot `senser` adjustments) or uses the `0x83` Interrupt IN endpoint (`64 B`) remains unverified and requires strictly passive USBPcap observation or firmware disassembly.
