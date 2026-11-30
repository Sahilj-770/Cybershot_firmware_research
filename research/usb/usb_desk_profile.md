# Stage 1 USB Desk Profile — Sony Cyber-shot DSC-W730

## Known Connector & Interface Specifications
- **Physical Port (`CONFIRMED`):** `CN706` (`1-820-333-21` Multi Connector) on `SY-1005`, an 8-pin proprietary UC-E6-like mini connector shared across `DSC-W310`–`W730` and `H90`.
  - Documented cable pinout (`pinoutguide.com`): Pin `1` = `VCC` (*Note: standard third-party data-only pinout marks Pin 1 "Not for charge", whereas Sony's User Guide `44436391` confirms `[USB Power Supply]` charging/power via Sony's dedicated cable — verify behavior passively*), Pin `2` = `D-`, Pin `3` = `GND`, Pin `4` = `D+`, Pin `8` = `GND` (remaining pins carry composite AV/detect signals).
- **USB Speed & Clocking (`CONFIRMED`):** USB 2.0 Hi-Speed (480 Mbps), clocked via `IC102` `GEN_CLK_48MHZ` into `IC2001` (`USB_D`, `XUSB_*` signals on Page 6).
- **USB Vendor ID (`CONFIRMED`):** `0x054C` (Sony Corp.).
- **Observed USB Charging / Powered-Off Mode (`CONFIRMED` via `EV-001`):**
  - `VID 0x054c`, `PID 0x0831`, `bcdDevice 0x0100`, `bcdUSB 0x0200` (**Full Speed**, `bMaxPacketSize0=64`)
  - `iManufacturer = "Sony"`, `iProduct = "USB Bus-powered Device"`, `iSerialNumber = "<USB_SERIAL_REDACTED>"`
  - `bmAttributes = 0x80` (Bus-powered), `bMaxPower = 500 mA`
  - `Interface 0`: `HIDClass` (`0x03/0x00/0x00`), `bcdHID = 0x0111`, 19-byte HID report descriptor, `Interrupt IN` EP `0x83` (`8 B`, `bInterval = 1`)
  - Governed on Windows 11 by `C:\Windows\INF\oem20.inf` (`SonyUsbHid.cat`, `8.1.1.2`), disabling USB selective suspend (`EnhancedPowerManagementEnabled = 0`).
- **Observed USB Mass Storage Mode (`CONFIRMED` via `EV-002` & `EV-003`):**
  - `VID 0x054c`, `PID 0x0704`, `bcdDevice 0x0100`, `bcdUSB 0x0200` (**High Speed** `480 Mbps`, `bMaxPacketSize0=64`)
  - `iManufacturer = "Sony"`, `iProduct = "DSC-W730"`, `iSerialNumber = "<USB_SERIAL_REDACTED>"`
  - `bmAttributes = 0x80` (Bus-powered), `bMaxPower = 500 mA`
  - `Interface 0`: Mass Storage Bulk-Only Transport (`0x08/0x06/0x50`) with **3 endpoints**: `0x81` Bulk IN (`512 B`), `0x02` Bulk OUT (`512 B`), and unexpected `0x83` Interrupt IN (`64 B`, `bInterval = 8`) (`raw_hex`: `0902270001010080fa0904000003080650000705810200020a0705020200020a07058303400008`)
  - Simultaneous 3-LUN SCSI topology (`USBSTOR\DISK&VEN_SONY&PROD_DSC&REV_1.00\<USB_SERIAL_REDACTED>&0..2`, `FirmwareRevision: 1.00`, standard 36-B SPC-2 `INQUIRY` `"Sony" / "DSC" / "1.00"` with zero vendor tail bytes): LUN 0 SD card (`FAT32`), LUN 1 ~27.7 MiB internal NAND (`FAT16` superfloppy `eb fe 90`, `56,833` reported LBAs), LUN 2 `PMHOME` virtual `20 MiB` (`FAT12` superfloppy `eb fe 90`, `40,961` reported LBAs; audited in [msc_storage_protocol_report.md](../protocols/msc_storage_protocol_report.md)).
- **Observed USB `PTP/MTP` Mode (`CONFIRMED` via `EV-014` & `EV-015`):**
  - `VID 0x054c`, `PID 0x078c`, `bcdDevice 0x0100`, `bcdUSB 0x0200` (**High Speed** `480 Mbps`, `bMaxPacketSize0=64`)
  - `iManufacturer = "Sony"`, `iProduct = "DSC-W730"`, `iSerialNumber = "<USB_SERIAL_REDACTED>"`
  - `bmAttributes = 0x80` (Bus-powered), `bMaxPower = 500 mA`
  - `Interface 0`: Still Image / PTP (`0x06/0x01/0x01`) with **3 endpoints**: `0x81` Bulk IN (`512 B`), `0x02` Bulk OUT (`512 B`), and `0x83` Interrupt IN (`64 B`, `bInterval = 9`) (`raw_hex`: `0902270001010080fa0904000003060101000705810200020a0705020200020a07058303400009`)
  - Exposes **only** `s30001` (`Removable storage` SD card, `DCF`, `3,939,500,032 B`); internal NAND (`F:\`) and `PMHOME` (`G:\`) are hidden.
  - Raw PTP `GetDeviceInfo (0x1001)` (`0x2001 OK`, `227 B`): `VendorExtensionDesc = "FUJITSU PTP Extensions"` (`0x00000006`, `MTP 0.96`), `Manufacturer = "customer"`, `Model = "Sony Digital Still Camera"`, `SerialNumber = "0123456789  "`, `17` read/browse operations (`0x1001..0x101B`, `0x9801..0x9805`), empty `CaptureFormats` (`[]`), zero Sony `0x92xx`/`0x90xx` opcodes. See [ptp_protocol_report.md](../protocols/ptp_protocol_report.md).

## Documented USB Operating Modes (`Sony Help Guide 44436391`)
`MENU → Setup → Main Settings → USB Connect Setting`:
1. **`Mass Storage` (Default):** Exposes storage (`LUN Setting`: `Multi` vs `Single` for internal ~27 MB memory vs. inserted SD/MS card) as a standard USB Mass Storage (`MSC`) drive. Required to export MP4 videos.
2. **`PTP/MTP`:** Exposes camera under Picture Transfer Protocol / Media Transfer Protocol for still photo import. Sony explicitly notes MP4 movies cannot be exported in `PTP/MTP` mode.
3. **`USB Power Supply` (`On` default / `Off`):** Controls whether the camera draws power/charges from USB host VBUS.

## Known Community USB Observations (Context Only)
- **`libgphoto2` / `gphoto2` (`STRONGLY SUPPORTED`):** Standard PTP file download works on Sony Cyber-shot W-series in PTP mode, while remote shutter trigger (`--capture-image`), live view, and exposure parameter control are **unsupported** in firmware.
- **`Sony-PMCA-RE` `senser` Mode (`CONFIRMED` Failure on `DSC-W830`):** Sony's factory adjustment software uses a USB `senser` / vendor SCSI mode guarded by `readHasp()` challenge-response (`senser.py`). Attempting `pmca-gui` service mode against the sister `DSC-W830` (`Issues #703`, `#719`) fails with `libusb0-dll:err [_usb_reap_async] timeout error` / `GenericUsbException`.
- **Stage 3 Rule:** We will **not** send `Sony-PMCA-RE` vendor commands or replace Windows drivers with `Zadig` during Stage 3. Observe native enumeration passively via `UsbTreeView` + `Wireshark/USBPcap` first.
