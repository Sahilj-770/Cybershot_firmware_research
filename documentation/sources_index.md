# Sources Index — Sony Cyber-shot DSC-W730

Ranked by the project evidence hierarchy (`Tier 1` = Official Sony service docs → `Tier 9` = secondary blogs). Only directly verified URLs and document references are listed.

## Tier 1 — Official Sony Service Documentation
1. **Sony DSC-W730 Service Manual Level 3 (`9-834-709-11`, Ver. 1.0, 2012.11, 26 pp.)** — Supports board IDs (`SY-1005`, `DOC-6005`, `RL-1003`, `MA-1004`, `MM-1002`, `SW-1002`), complete Pages 2–5 electrical parts list (`IC2001` `6-718-350-01`, `IC2301` `H9YA1GA1...`, `IC402` `6-716-760-01`, `IC001` `6-716-806-01` & `6-718-605-01`, `IC102` `6-718-290-01`, `IC401` `6-715-211-01`, `IC051/052`, `IC2002`, `X101`, `X2002`, `BT900`, `CN706`), and Page 6 Overall Block Diagram:
   - Page 1: https://www.scribd.com/document/730532864/Sony-DSC-W730-Service-Manual-View-online-or-Download-repair-manual1
   - Page 2: https://www.scribd.com/document/730532893/Sony-DSC-W730-service-manual-Page-2
   - Page 3: https://www.scribd.com/document/730532886/Sony-DSC-W730-service-manual-Page-3
   - Page 4: https://www.scribd.com/document/730532874/Sony-DSC-W730-service-manual-Page-4
   - Page 5: https://www.scribd.com/document/730532856/Sony-DSC-W730-service-manual-Page-5
   - Page 6: https://www.scribd.com/document/730532845/Sony-DSC-W730-service-manual-Page-6
   - *(Note: Pages 7–26 schematics/board views require direct manual download/login and are not yet archived locally.)*
2. **Sony DSC-W630 Service Manual (`9-834-628-11` / `983462811`)** — Supports `DSC-W630` sharing `6-718-350-01` (`MB91696AEBGL-G-K2ERE1`), `6-718-376-01` (`PST8422RL`), and `H9YA1GA1GHMYAR-2YMR-C`, with `MB44C022PW-G-ERE1`:
   - https://www.emanuals.com/sony-cyber-shot-dsc-w630-service-manual-repair-guide.html
3. **Sony DSC-W830 Service Manual (`9-834-779-11` / `VER.1.1`)** — Supports `SY-1035` (`A-2031-808-A`) main board and `MB91`-family controller lineage:
   - https://www.manualslib.com/manual/2053847/Sony-Dsc-W830.html
   - https://elektrotanya.com/sony_dsc-w830_ver.1.1.pdf/download.html
   - https://www.scribd.com/document/846350800/sony-dsc-w830-ver-1-1
4. **Sony DSC-W710 Parts / Service Listing** — Supports `DSC-W710` Product Exchange service classification (no Level 3 board schematic):
   - https://elektrotanya.com/sony_dsc-w710_parts.pdf/download.html

## Tier 2 — Official Sony Specifications, Manuals & Support Portals
5. **Sony DSC-W730 Specifications** — Supports sensor, lens, BIONZ marketing name, shutter, ISO, ND aperture (`F3.3/F8.0`), EV (`±2.0`), USB 2.0/PTP/Mass Storage:
   - https://www.sony-asia.com/electronics/support/compact-cameras-dsc-w-series/dsc-w730/specifications
6. **Sony DSC-W730 Downloads Portal** — Supports absence of any official Sony firmware updates:
   - https://www.sony.com/electronics/support/product/dsc-w730/downloads
7. **Sony DSC-W710/W730 Help Guide (`44436391`) & Instruction Manuals** — Supports `USB Connect Setting`, `USB Power Supply`, `LUN Setting`, ~27 MB internal memory, ~29 min / ~15 min (`2 GB` at 720p Fine) movie caps, Self-Diagnosis codes, lack of intervalometer/RAW:
   - https://helpguide.sony.net/gbmig/44436391/v1/eng/contents/09/03/01/01.html
   - https://helpguide.sony.net/gbmig/44436391/v1/eng/contents/11/03/01/01.html
   - https://www.sony.com/electronics/support/res/manuals/4445/44454005M.pdf
   - https://www.sony.com/electronics/support/res/manuals/W001/W0014388M.pdf

## Tier 4 — OEM Parts & Component Manufacturer Sources
8. **Sony Encompass / SonyParts Cross-References** — Maps Sony stock codes to exact IC part numbers:
   - `6-718-350-01` → `MB91696AEBGL-G-K2ERE1`: https://partstore.encompass.com/item/9294610/Sony/6-718-350-01/
   - `6-718-605-01` → `MB44C027PW-G-ERE1`: https://encompass.com/item/10332311/SONY/6-718-605-01/
   - `6-718-290-01` → `IDT6P40195NBG8`: https://sony.encompass.com/item/10365617/Sony/6-718-290-01/
   - `6-716-760-01` → `R2J30503LG`: https://sonyparts.com/products/6-716-760-01
   - `A-1903-145-A` → `SY-1005` Mounted C.Board: https://sony.encompass.com/item/9596692/Sony/A-1903-145-A/
   - `6-716-806-01` (`R2J20071DNS`), `6-718-376-01` (`PST8422RL`), `6-715-211-01` (`MM3404A28URE`) verified via Sony parts & service manual cross-index (`manuals.plus`, `emanuals.com`, `encompass.com`).
   - `H9YA1GA1GHMYAR2YM` SK Hynix MCP catalog: https://www.omo-ic.com/chip/7c8/h9ya1ga1ghmyar2ym-1190.html
9. **Fujitsu `MB91696AM` 6th-Gen Milbeaut Announcement (Feb 8, 2011)** — Supports dual ARM cores (up to 288 MHz), 216 MHz ISP, 65nm CMOS, FBGA-385, Full HD H.264 codec (`Engadget` / `The New Camera` coverage of Fujitsu press release).

## Tier 6–8 — Established Reverse-Engineering Repositories & Technical Research
10. **ExifTool (`exiftool/exiftool`)** — Supports `DSC-W730` emitting Sony MakerNotes (`Tag9402` = `0x0e 0x00`, shared with `DSC-H90/W650/W690/WX10` vs. `0x10 0x01` on `CXD4132` `DSC-WX80`):
    - https://github.com/exiftool/exiftool/blob/master/lib/Image/ExifTool/Sony.pm
    - https://github.com/exiftool/exiftool/blob/master/html/models.html
11. **`ma1co` Sony RE Ecosystem (`fwtool.py`, `OpenMemories`, `Sony-PMCA-RE`)** — Proves `DSC-W730`/`W630`/`W830` are absent from `CXD`/`Android` tooling, explains `R2J30503LG` ("Bonobo" H8 core), and documents `DSC-W830` USB `senser` timeout failures:
    - https://raw.githubusercontent.com/ma1co/fwtool.py/master/devices.yml
    - https://raw.githubusercontent.com/ma1co/OpenMemories-Framework/master/docs/Cameras.md
    - https://raw.githubusercontent.com/ma1co/OpenMemories-Docs/master/hardware.rst
    - https://raw.githubusercontent.com/ma1co/Sony-PMCA-RE/master/pmca/platform/backend/senser.py
    - https://github.com/ma1co/Sony-PMCA-RE/issues/703
    - https://github.com/ma1co/Sony-PMCA-RE/issues/719
    - https://github.com/ma1co/Sony-PMCA-RE/issues/192
12. **Connector & Industry Cross-Checks**
    - 8-pin UC-E6 USB cable pinout (`DSC-W730` listed compatible): https://pinoutguide.com/DigitalCameras/sony_w310_usb_pinout.shtml
    - DPReview 2013 launch (`DSC-WX80` CMOS vs `DSC-W730` CCD sharing 8× lens): https://www.dpreview.com/articles/2007497835/sony-launches-dsc-wx80-bsi-cmos-and-w730-w710-tf1-h200-16mp-ccd-camera/
    - Georg Lukas (`op-co.de`) Milbeaut `MB91696` / `RELC` compression & Samsung `WB200F/WB250F/WB800F` RE: https://op-co.de/
