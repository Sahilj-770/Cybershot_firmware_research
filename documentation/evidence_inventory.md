# Evidence Inventory — Sony Cyber-shot DSC-W730

**Policy:** Files under `evidence/` are immutable primary artifacts captured directly from our physical camera or official primary media. Store SHA-256 hashes upon ingestion and perform all parsing/modification only on copies inside `analysis/`.

## Captured Evidence Index

| Evidence ID | Stage | Category | Path | SHA-256 | Notes / Status |
|---|---|---|---|---|---|
| **EV-001** | Stage 2/3 | `usb` | `evidence/usb/usb_054c_0831_charging.json` | `B8AADEB3C9720F4960339BBDDAF036181032E4C47100AF0E06DB8CEDFF6E73BA` | Passive USB Hub descriptor dump of powered-off/charging camera (`VID 0x054c`, `PID 0x0831`, Full Speed HID `USB Bus-powered Device`, `500 mA`, Serial `<USB_SERIAL_REDACTED>`). Immutable (local-only). |
| **EV-002** | Stage 2/3 | `usb` | `evidence/usb/usb_054c_0704_msc.json` | `D3574CA4D3B4DB5B563A41204971F06D9671D2C6FB4502401FDBC555F9B5238F` | Passive USB Hub descriptor dump of powered-ON Mass Storage mode (`VID 0x054c`, `PID 0x0704`, High Speed `DSC-W730`, EPs `0x81`/`0x02`/`0x83`). Immutable. |
| **EV-003** | Stage 2/3 | `usb` | `evidence/usb/usb_luns_wmi_054c_0704.txt` | `FCDCD6AC59A24142E5B1F7CDF67D39B8E65F027966C830F1A37A0EA6AD611120` | Read-only Windows WMI/disk enumeration showing 3 simultaneous SCSI LUNs (`E:\` SD, `F:\` Internal NAND FAT, `G:\` `PMHOME`). Immutable. |
| **EV-004** | Stage 2 | `usb` | `evidence/usb/pmhome_FOR_MAC.URL` | `63486C4A74FEECC6218C5ED37699CE6BF659CD9A6CFB5D8111729BEE77134D66` | Read-only copy from `G:\FOR_MAC.URL` (`PMHOME` virtual/partition LUN 2). Immutable. |
| **EV-005** | Stage 2 | `usb` | `evidence/usb/pmhome_FOR_WIN.URL` | `94AD72AE7BB5C744FCBD3914FAC5F64F98B0F8F46B4C744CFB2EDF842028BBAD` | Read-only copy from `G:\FOR_WIN.URL` (`PMHOME` LUN 2). Immutable. |
| **EV-006** | Stage 2 | `usb` | `evidence/usb/pmhome_LICENSE.TXT` | `B6945B5E35F15B2FBB396D5EEC50ED26B8B4958076143D4639E1297CB73606D5` | Read-only copy from `G:\LICENSE\LICENSE.TXT` (6,406 B OpenSSL + SSLeay dual license). Immutable. |
| **EV-007** | Stage 2 | `usb` | `evidence/usb/pmhome_REGISTER.url` | `8853893571EF91FD13C4DFD28DFE14AD9B66A105E75A105FF2B5FC09C1352D83` | Read-only copy from `G:\INFO\REGISTER.url` (runtime-generated `PRODUCTCODE_SERIALNUMBER` & `CHECK_CODE_II`). Immutable. |
| **EV-008** | Stage 2 | `usb` | `evidence/usb/internal_VOLUMEID.IND` | `1234799A24518E45A8298904B77726D19F6DF389182341F79B9DE551726B2FAB` | Read-only copy from `F:\VOLUMEID.IND` (9 B, retains `Hidden` attribute — query with `-Force`). Immutable. |
| **EV-009** | Stage 2 | `video` | `evidence/video/MAH00477.MP4` | `CFFC8EA91CC77B0DAE54B2464E5DED332A445639134146FB9247AF1E26ED69D5` | Unmodified MP4 clip from camera (`20,700,835 B`, `13.91 s`, H.264 Main@L4.0 `1280×720` @ `29.97 fps`). Immutable. |
| **EV-010** | Stage 2 | `video` | `evidence/video/MAH00477.THM` | `E724F92FE89D2838B4AF61784793590791A2DF3D430910ACB586B99AC9254A36` | Unmodified companion `160×120` DCF JPEG thumbnail for `MAH00477.MP4`. Immutable. |
| **EV-011** | Stage 2/4 | `exif` | `evidence/exif/DSC00476_exiftool_readonly.json` | `AA675EEA3A5655EF63322C96CB91C8B3E260B2E04248AA9451E5759D2E0C3CCF` | Read-only `exiftool -a -u -G1 -H -json` metadata dump of `E:\DCIM\100MSDCF\DSC00476.JPG` (image pixels omitted). Immutable. |
| **EV-012** | Stage 2/4 | `exif` | `evidence/exif/MAH00477_exiftool.json` | `27F5E06AD97755DF4A315B569CB35BCF8822C29CCB6E1D7B5491328A9C369B13` | Read-only `exiftool` JSON dump of `MAH00477.MP4` & `MAH00477.THM`. Immutable. |
| **EV-013** | Stage 2/4 | `exif` | `evidence/exif/MAH00477_ffprobe.json` | `E7F617595D39105CAFDFBA4893A66A57172B84A5F13E65E0B9AC82638B8598C1` | Read-only `ffprobe` container/stream JSON dump of `MAH00477.MP4`. Immutable. |
| **EV-014** | Stage 2/3 | `usb` | `evidence/usb/usb_054c_078c_ptp.json` | `E15B5717443AFBAB3AF908BD7028895F23A7B8967427D494C058D1FFCF750D54` | Passive USB Hub descriptor dump of `PTP/MTP` mode (`VID 0x054c`, `PID 0x078c`, High Speed `0x06/0x01/0x01`, EPs `0x81`/`0x02`/`0x83`). Immutable. |
| **EV-015** | Stage 3/5 | `usb` | `evidence/usb/wpd_054c_078c_ptp.json` | `8D05728002C5E5C1299279B841E2331D6691CF9901D276104112546835C2830C` | Read-only WPD capabilities, `s30001` storage metadata, empty vendor opcodes, and raw 227-B ISO 15740 `0x1001 GetDeviceInfo` (`FUJITSU PTP Extensions`). Immutable. |
| **EV-016** | Stage 2/4 | `photos` | `evidence/photos/DSC00478.JPG` | `C34BFE0F426BB286D7B47D117F2124F4E97DC335612025E88E4E0B65DB67C527` | Controlled test still (`iAuto`, `1/30 s`, `f/3.3`, `ISO 200`, `4.5 mm`, `6,668,292 B`). Immutable. |
| **EV-017** | Stage 2/4 | `photos` | `evidence/photos/DSC00479.JPG` | `F2FEE3A39B1806700ADD0121B49734F4E1FFDDB45BF961C9FB2BD072B874F795` | Controlled test still (`iAuto`, `1/30 s`, `f/3.3`, `ISO 250`, `4.5 mm`, `6,728,831 B`). Immutable. |
| **EV-018** | Stage 2/4 | `photos` | `evidence/photos/DSC00480.JPG` | `3CA2CC604EFA746C943EA3C37F4B1769DF6887BD3B99998EDDE981D78B85B14C` | Controlled test still (`Program AE`, `1/30 s`, `f/3.3`, `ISO 80`, `4.5 mm`, `6,213,624 B`). Immutable. |
| **EV-019** | Stage 2/4 | `photos` | `evidence/photos/DSC00481.JPG` | `EB77365AD6FC0EF65123DD79ED1469E0AF2792B31C1A468A367F629C23229654` | Controlled test still (`Program AE`, `1/30 s`, `f/3.3`, `ISO 100`, `4.5 mm`, `6,783,938 B`). Immutable. |
| **EV-020** | Stage 2/4 | `photos` | `evidence/photos/DSC00482.JPG` | `3869F58493591F1C0C553A3630A3476CD1125627F915BBA2DB5089BAA9288E6E` | Controlled test still (`Program AE`, `1/30 s`, `f/3.3`, `ISO 200`, `4.5 mm`, `6,728,642 B`). Immutable. |
| **EV-021** | Stage 2/4 | `photos` | `evidence/photos/DSC00483.JPG` | `71FD2AA5936ABD7353BD78FC390D133F0EF8D53699CAA6FBCA581708B13DBCED` | Controlled test still (`Program AE`, `1/30 s`, `f/3.3`, `ISO 400`, `4.5 mm`, `6,537,109 B`). Immutable. |
| **EV-022** | Stage 2/4 | `photos` | `evidence/photos/DSC00484.JPG` | `A65E91077D9331340E33E13F6B538B687C63C0328660471783A276514E88135D` | Controlled test still (`Program AE`, `1/80 s`, `f/3.3`, `ISO 3200`, `4.5 mm`, `4,926,747 B`). Immutable. |
| **EV-023** | Stage 2/4 | `photos` | `evidence/photos/DSC00485.JPG` | `493DABFAEED5F7D9582AE6246E5A2640AF6A34A704C01B035ACB4CB928BD94D4` | Controlled test still (`Program AE`, `0.6 s`, `f/3.3`, `ISO 3200`, `4.5 mm`, `6,744,028 B`). Immutable. |
| **EV-024** | Stage 2/4 | `photos` | `evidence/photos/DSC00486.JPG` | `2A605D092100FA464266777977E0FD90FA027F5BBB80A87A80453C303B88D3AA` | Controlled test still (`Program AE` + `+2 EV`, `1.0 s`, `f/3.3`, `ISO 3200`, `4.5 mm`, `6,661,633 B`). Immutable. |
| **EV-025** | Stage 4 | `exif` | `evidence/exif/DSC00478_00486_exiftool.json` | `F8E2641761EE278FD3B6217836F7152C055E90C0B623046EE7010AE27BB553C6` | Full `exiftool -a -u -G1 -H -json` dump for `DSC00478`–`DSC00486`. Immutable. |
| **EV-026** | Stage 5 | `usb` | `evidence/usb/scsi_storage_054c_0704.json` | `8ADF1CE1DFDED2B392F76867C708CF14AE7B73D722F550C98852BD94D603D5CB` | Read-only `IOCTL_STORAGE_QUERY_PROPERTY`, `DISK_GEOMETRY_EX`, and 512-byte FAT VBR inspection across `E:\`, `F:\`, `G:\`. Immutable. |

## Expected Next Additions
- `evidence/usb/` — Optional passive `Wireshark`/`USBPcap` `.pcapng` traces of `054C:0704` (`0x83` Interrupt IN / SCSI `INQUIRY`).
- `evidence/photos/` & `evidence/video/` — Optional `640×480` MP4, `Sweep Panorama`, tele (`36 mm`), bright ND (`f/8.0`), or Picture Effect samples if needed.
- `evidence/exif/` — Raw `exiftool -a -u -G1 -json` and `ffprobe -show_format -show_streams` outputs generated from the original `evidence/photos/` and `evidence/video/` files.
- `evidence/firmware/` & `evidence/hardware/` — Empty until/unless a safe, legitimate acquisition or justified teardown occurs.
