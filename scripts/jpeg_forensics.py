"""Strictly read-only Stage 4 JPEG/MPF/MakerNote binary analyzer for Sony DSC-W730 stills.

Parses dual-JPEG MPF containers (MPImage1 + MPImage2), DQT quantization matrices,
SOF0 subsampling, trailing bytes after EOI, and extracts full-length Sony MakerNote
IFD tags (notably 0x9400..0x940e) to compute exact cross-shot byte differentials.
"""

from __future__ import annotations

import argparse
import json
import struct
import sys
from pathlib import Path
from typing import Any

STANDALONE_MARKERS = {0xD8, 0xD9, 0x01, 0xD0, 0xD1, 0xD2, 0xD3, 0xD4, 0xD5, 0xD6, 0xD7}

def _build_sony_dec249() -> bytes:
    lut = list(range(256))
    for p in range(249):
        lut[(p * p * p) % 249] = p
    return bytes(lut)


SONY_DEC_249 = _build_sony_dec249()


def decrypt_sony_249(raw: bytes) -> bytes:
    """Invert Sony's mod-249 cubic substitution cipher."""
    return raw.translate(SONY_DEC_249)



def _u16(buf: bytes, off: int, le: bool) -> int:
    return struct.unpack_from("<H" if le else ">H", buf, off)[0]


def _u32(buf: bytes, off: int, le: bool) -> int:
    return struct.unpack_from("<I" if le else ">I", buf, off)[0]


def parse_jpeg_stream(data: bytes, start: int = 0) -> dict[str, Any]:
    """Walk JPEG markers starting at SOI and stop at EOI."""
    if data[start : start + 2] != b"\xff\xd8":
        raise ValueError(f"Expected SOI (FFD8) at offset {start}")

    pos = start + 2
    segments: list[dict[str, Any]] = [{"marker": "SOI", "offset": start, "length": 0}]
    dqt_tables: list[dict[str, Any]] = []
    sof0_info: dict[str, Any] = {}
    app1_exif: bytes = b""
    eoi_offset = None

    while pos < len(data):
        if data[pos] != 0xFF:
            raise ValueError(f"Sync lost before marker at {pos:#x}: {data[pos:pos+4].hex()}")
        while pos < len(data) and data[pos] == 0xFF:
            pos += 1
        if pos >= len(data):
            break
        code = data[pos]
        marker_off = pos - 1
        pos += 1

        if code == 0xD9:
            eoi_offset = pos
            segments.append({"marker": "EOI", "offset": marker_off, "end": pos})
            break
        if code in STANDALONE_MARKERS:
            segments.append({"marker": f"0xFF{code:02X}", "offset": marker_off})
            continue

        seg_len = struct.unpack_from(">H", data, pos)[0]
        payload = data[pos + 2 : pos + seg_len]
        end = pos + seg_len
        label = f"0xFF{code:02X}"
        if 0xE0 <= code <= 0xEF:
            tag = payload[:6].split(b"\x00", 1)[0].decode("ascii", errors="replace")
            label = f"APP{code - 0xE0}({tag})"
            if code == 0xE1 and payload.startswith(b"Exif\x00\x00"):
                app1_exif = payload[6:]
        elif code == 0xDB:
            label = "DQT"
            p = 0
            while p < len(payload):
                pq_tq = payload[p]
                prec = pq_tq >> 4
                tid = pq_tq & 0x0F
                p += 1
                step = 1 if prec == 0 else 2
                vals = [
                    payload[p + i] if prec == 0 else struct.unpack_from(">H", payload, p + i * 2)[0]
                    for i in range(64)
                ]
                dqt_tables.append({"id": tid, "precision_bits": 8 if prec == 0 else 16, "zigzag": vals})
                p += 64 * step
        elif code in (0xC0, 0xC2):
            label = "SOF0" if code == 0xC0 else "SOF2"
            bits = payload[0]
            h, w = struct.unpack_from(">HH", payload, 1)
            ncomp = payload[5]
            comps = []
            for i in range(ncomp):
                cid, hv, qid = payload[6 + i * 3 : 9 + i * 3]
                comps.append({"id": cid, "h": hv >> 4, "v": hv & 0xF, "qt": qid})
            sof0_info = {"width": w, "height": h, "bits": bits, "components": comps}
        elif code == 0xC4:
            label = "DHT"
        elif code == 0xDD:
            label = "DRI"
        elif code == 0xDA:
            # Scan entropy-coded data until next non-stuffed marker (0xFF followed by non-0x00 and not RST0..RST7)
            segments.append({"marker": "SOS", "offset": marker_off, "header_length": seg_len})
            scan = end
            while scan < len(data) - 1:
                idx = data.find(b"\xff", scan)
                if idx == -1 or idx + 1 >= len(data):
                    raise ValueError("Unterminated SOS entropy stream")
                nxt = data[idx + 1]
                if nxt == 0x00 or (0xD0 <= nxt <= 0xD7) or nxt == 0xFF:
                    scan = idx + 1 if nxt == 0xFF else idx + 2
                    continue
                pos = idx
                break
            continue

        segments.append({"marker": label, "offset": marker_off, "length": seg_len})
        pos = end

    return {
        "start": start,
        "end": eoi_offset,
        "segments": segments,
        "dqt_tables": dqt_tables,
        "sof": sof0_info,
        "app1_exif": app1_exif,
    }


def extract_sony_makernote(tiff: bytes) -> dict[str, str]:
    """Read Sony MakerNote IFD tags (0x94xx binary blocks and scalar tags) from APP1 TIFF."""
    if len(tiff) < 8:
        return {}
    le = tiff[:2] == b"II"
    if not le and tiff[:2] != b"MM":
        return {}

    def read_ifd(ifd_off: int) -> list[tuple[int, int, int, bytes]]:
        cnt = _u16(tiff, ifd_off, le)
        out = []
        type_sizes = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 7: 1, 9: 4, 10: 8}
        for i in range(cnt):
            ent = ifd_off + 2 + i * 12
            tag = _u16(tiff, ent, le)
            typ = _u16(tiff, ent + 2, le)
            num = _u32(tiff, ent + 4, le)
            total = num * type_sizes.get(typ, 1)
            raw = tiff[ent + 8 : ent + 12] if total <= 4 else tiff[_u32(tiff, ent + 8, le) : _u32(tiff, ent + 8, le) + total]
            out.append((tag, typ, num, raw))
        return out

    ifd0_off = _u32(tiff, 4, le)
    exif_off = None
    for tag, _, _, raw in read_ifd(ifd0_off):
        if tag == 0x8769:
            exif_off = struct.unpack_from("<I" if le else ">I", raw, 0)[0]
    if exif_off is None:
        return {}

    mn_off = None
    mn_len = 0
    for tag, _, _, raw in read_ifd(exif_off):
        if tag == 0x927C:
            # Re-read offset directly from ExifIFD entry
            cnt = _u16(tiff, exif_off, le)
            for i in range(cnt):
                ent = exif_off + 2 + i * 12
                if _u16(tiff, ent, le) == 0x927C:
                    mn_off = _u32(tiff, ent + 8, le)
                    mn_len = _u32(tiff, ent + 4, le)
                    break
    if mn_off is None:
        return {}

    header = tiff[mn_off : mn_off + mn_len]
    if not header.startswith(b"SONY DSC \x00\x00\x00"):
        return {}
    mn_ifd = mn_off + 12
    blocks: dict[str, str] = {}
    for tag, typ, num, raw in read_ifd(mn_ifd):
        if 0x9400 <= tag <= 0x94FF or (typ == 7 and len(raw) >= 8):
            blocks[f"0x{tag:04x}"] = raw.hex()
    return blocks


def decode_w730_telemetry(mn: dict[str, str]) -> dict[str, Any]:
    """Decode validated DSC-W730 telemetry fields from Sony MakerNote blocks."""
    out: dict[str, Any] = {}
    if "0x9401" in mn:
        d1 = decrypt_sony_249(bytes.fromhex(mn["0x9401"]))
        if len(d1) >= 0xA38:
            gain_a, gain_b = struct.unpack_from(">hh", d1, 0xA20)
            vd_ticks, gain_trim = struct.unpack_from(">Hh", d1, 0xA34)
            grid = d1[0x100:0x163]
            out["0x9401"] = {
                "gain_q8_pair": [gain_a, gain_b],
                "effective_iso": round(100.0 * (2.0 ** (-gain_a / 256.0)), 2),
                "vd_ticks_1_30s": vd_ticks,
                "gain_trim_q8": gain_trim,
                "radial_grid_11x9": {"corner": grid[0], "center": grid[49], "sum": sum(grid)},
                "flash_flag_0x980": d1[0x980],
                "iso_step_0x982": d1[0x982],
            }
    if "0x9408" in mn:
        d8 = decrypt_sony_249(bytes.fromhex(mn["0x9408"]))
        if len(d8) >= 700:
            out["0x9408"] = {
                "long_exp_mode_0x55": d8[0x55],
                "tail_words_664": list(struct.unpack_from(">4H", d8, 664)),
                "tail_signed_676": list(struct.unpack_from(">6h", d8, 676)),
                "tail_curve_688": list(d8[688:698]),
            }
    if "0x3000" in mn:
        d3 = bytes.fromhex(mn["0x3000"])
        if len(d3) >= 0x44 and d3[:2] == b"MM":
            out["0x3000"] = {
                "face_offset": struct.unpack_from(">H", d3, 2)[0],
                "module_tag": d3[0x34:0x44].split(b"\x00", 1)[0].decode("ascii", errors="replace"),
            }
    return out


def analyze_files(paths: list[Path]) -> dict[str, Any]:
    per_file: list[dict[str, Any]] = []
    block_series: dict[str, list[tuple[str, bytes]]] = {}

    for path in paths:
        data = path.read_bytes()
        img1 = parse_jpeg_stream(data, 0)
        e1 = img1["end"]
        img2 = parse_jpeg_stream(data, e1) if e1 and data[e1 : e1 + 2] == b"\xff\xd8" else None
        trailing = len(data) - (img2["end"] if img2 else e1 or len(data))
        mn = extract_sony_makernote(img1["app1_exif"])
        for tag, hx in mn.items():
            block_series.setdefault(tag, []).append((path.name, bytes.fromhex(hx)))
        per_file.append(
            {
                "file": path.name,
                "size": len(data),
                "mpimage1": {
                    "length": e1,
                    "sof": img1["sof"],
                    "dqt_count": len(img1["dqt_tables"]),
                    "dqt_tables": img1["dqt_tables"],
                    "segments": [s["marker"] for s in img1["segments"]],
                },
                "mpimage2": (
                    {
                        "start": img2["start"],
                        "length": img2["end"] - img2["start"],
                        "sof": img2["sof"],
                        "dqt_luma_first8": img2["dqt_tables"][0]["zigzag"][:8] if img2["dqt_tables"] else [],
                        "segments": [s["marker"] for s in img2["segments"]],
                    }
                    if img2
                    else None
                ),
                "trailing_bytes_after_final_eoi": trailing,
                "makernote_block_lengths": {k: len(v) // 2 for k, v in mn.items()},
                "decoded_w730_telemetry": decode_w730_telemetry(mn),
            }
        )

    makernote_diffs: dict[str, Any] = {}
    for tag, entries in sorted(block_series.items()):
        dec_entries = [(n, decrypt_sony_249(b) if tag.startswith("0x94") else b) for n, b in entries]
        lens = sorted({len(b) for _, b in dec_entries})
        varying_offsets = []
        if len(lens) == 1 and lens[0] > 0:
            for idx in range(lens[0]):
                vals = [b[idx] for _, b in dec_entries]
                if len(set(vals)) > 1:
                    varying_offsets.append(
                        {"offset": idx, "hex_by_file": [f"{b[idx]:02x}" for _, b in dec_entries]}
                    )
        all_ff = all(all(byte == 0xFF for byte in b) for _, b in entries)
        makernote_diffs[tag] = {
            "lengths": lens,
            "all_ff": all_ff,
            "varying_byte_count": len(varying_offsets),
            "varying_offsets": varying_offsets[:48],
            "decrypted_first64_hex": dec_entries[0][1][:64].hex(),
        }

    return {"files": per_file, "makernote_diffs": makernote_diffs}


def run_self_test() -> None:
    # Build minimal valid JPEG + trailing second minimal JPEG + TIFF Sony MakerNote
    sof0 = b"\xff\xc0\x00\x0b\x08\x00\x01\x00\x01\x01\x01\x11\x00"
    dqt = b"\xff\xdb\x00\x43\x00" + bytes(range(1, 65))
    sos = b"\xff\xda\x00\x08\x01\x01\x00\x00\x3f\x00\xaa\xff\x00\xbb"
    j1 = b"\xff\xd8" + dqt + sof0 + sos + b"\xff\xd9"
    j2 = b"\xff\xd8" + sof0 + sos + b"\xff\xd9"
    parsed1 = parse_jpeg_stream(j1 + j2, 0)
    assert parsed1["end"] == len(j1)
    assert parsed1["sof"]["width"] == 1 and parsed1["dqt_tables"][0]["zigzag"][0] == 1
    parsed2 = parse_jpeg_stream(j1 + j2, parsed1["end"])
    assert parsed2["end"] == len(j1) + len(j2)

    # Synthetic TIFF with IFD0 -> ExifIFD(0x8769) -> MakerNote(0x927C) -> SONY DSC -> tag 0x9400
    hdr = b"II\x2a\x00\x08\x00\x00\x00"
    ifd0 = struct.pack("<HHHI", 1, 0x8769, 4, 1) + struct.pack("<I", 8 + 2 + 12 + 4) + b"\x00\x00\x00\x00"
    exif_off = len(hdr) + len(ifd0)
    mn_off = exif_off + 2 + 12 + 4
    payload = bytes.fromhex("dd01020304050607")
    mn_len = 12 + 2 + 12 + 4 + len(payload)
    exif_ifd = struct.pack("<HHHI", 1, 0x927C, 7, mn_len) + struct.pack("<I", mn_off) + b"\x00\x00\x00\x00"
    val_off = mn_off + 12 + 2 + 12 + 4
    mn_blob = (
        b"SONY DSC \x00\x00\x00"
        + struct.pack("<HHHI", 1, 0x9400, 7, len(payload))
        + struct.pack("<I", val_off)
        + b"\x00\x00\x00\x00"
        + payload
    )
    mn = extract_sony_makernote(hdr + ifd0 + exif_ifd + mn_blob)
    assert mn["0x9400"] == payload.hex()
    assert decrypt_sony_249(bytes.fromhex("3405f2d1")).hex() == "d00ed1dd"

    # Synthetic decoded MakerNote telemetry check
    b9401 = bytearray(2832)
    b9401[0x100:0x163] = bytes([8] * 99)
    b9401[0x131] = 128
    b9401[0x980], b9401[0x982] = 1, 0x1C
    struct.pack_into(">hh", b9401, 0xA20, -297, -297)
    struct.pack_into(">Hh", b9401, 0xA34, 19, -565)
    b9408 = bytearray(700)
    b9408[0x55] = 1
    struct.pack_into(">4H", b9408, 664, 99, 115, 0, 0x5BEB)
    struct.pack_into(">6h", b9408, 676, -17, 44, 44, -14, 144, 14)
    b9408[688:698] = bytes([128, 128, 118, 126, 137, 131, 125, 167, 162, 153])
    b3000 = bytearray(328)
    b3000[0:4] = b"MM\x00\x5e"
    b3000[0x34:0x3C] = b"THm2110\x00"
    enc = lambda raw: bytes((p * p * p) % 249 if p < 249 else p for p in raw).hex()
    dec = decode_w730_telemetry({"0x9401": enc(b9401), "0x9408": enc(b9408), "0x3000": bytes(b3000).hex()})
    assert dec["0x9401"]["effective_iso"] == 223.48 and dec["0x9401"]["vd_ticks_1_30s"] == 19
    assert dec["0x9401"]["radial_grid_11x9"]["center"] == 128 and dec["0x9408"]["long_exp_mode_0x55"] == 1
    assert dec["0x3000"]["face_offset"] == 94 and dec["0x3000"]["module_tag"] == "THm2110"
    print("self-test passed")


def main() -> int:
    ap = argparse.ArgumentParser(description="Analyze DSC-W730 MPF dual JPEGs and Sony MakerNote binary blocks.")
    ap.add_argument("inputs", nargs="*", help="JPEG file paths or globs.")
    ap.add_argument("--out", help="Optional UTF-8 JSON output file.")
    ap.add_argument("--test", action="store_true", help="Run self-test and exit.")
    args = ap.parse_args()

    if args.test:
        run_self_test()
        return 0

    files: list[Path] = []
    for pat in args.inputs:
        p = Path(pat)
        if p.exists():
            files.append(p)
        else:
            files.extend(sorted(Path(".").glob(pat)))
    if not files:
        print("No input files matched.", file=sys.stderr)
        return 1

    report = analyze_files(files)
    text = json.dumps(report, indent=2)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
        print(f"Wrote {args.out} ({len(files)} file(s))")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
