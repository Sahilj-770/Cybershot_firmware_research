"""Stage 10 non-invasive enhancement toolkit for Sony DSC-W730 media.

Provides three safe, zero-camera-modification workflows using Python stdlib + FFmpeg:
  1. preview       - Extract lossless embedded 1440x1080 MPImage2 from MPF JPEG.
  2. stack-burst   - Align and temporally average N burst stills via FFmpeg vidstab + tmix.
  3. enhance-video - 2-pass vidstab + hqdn3d + unsharp cleanup for DSC-W730 720p MP4s.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from jpeg_forensics import parse_jpeg_stream


def _run(cmd: list[str], cwd: Path | None = None) -> None:
    res = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Command failed ({res.returncode}): {' '.join(cmd)}\n{res.stderr[-600:]}")


def extract_preview(src: Path, dst: Path) -> int:
    """Extract embedded MPImage2 JPEG bytes verbatim without re-encoding."""
    data = src.read_bytes()
    img1 = parse_jpeg_stream(data, 0)
    e1 = img1["end"]
    if not e1 or data[e1 : e1 + 2] != b"\xff\xd8":
        raise ValueError(f"No MPImage2 found in {src}")
    img2 = parse_jpeg_stream(data, e1)
    preview = data[e1 : img2["end"]]
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(preview)
    return len(preview)


def stack_burst(inputs: list[Path], dst: Path, align: bool = True) -> None:
    """Temporally average N burst frames (with optional 2-pass vidstab alignment)."""
    if len(inputs) < 2:
        raise ValueError("stack-burst requires at least 2 input frames")
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise FileNotFoundError("ffmpeg executable not found on PATH")

    n = len(inputs)
    with tempfile.TemporaryDirectory(prefix="w730_burst_") as td:
        tmp = Path(td)
        ext = inputs[0].suffix.lower() or ".jpg"
        for i, p in enumerate(inputs, start=1):
            shutil.copy2(p, tmp / f"in_{i:04d}{ext}")

        pat = f"in_%04d{ext}"
        src_arg = pat
        if align:
            _run(
                [ffmpeg, "-y", "-hide_banner", "-i", pat, "-vf", "vidstabdetect=shakiness=5:accuracy=15:result=trf.trf", "-f", "null", "-"],
                cwd=tmp,
            )
            _run(
                [ffmpeg, "-y", "-hide_banner", "-i", pat, "-vf", "vidstabtransform=input=trf.trf:smoothing=0:crop=keep:optzoom=0", "aligned_%04d.png"],
                cwd=tmp,
            )
            src_arg = "aligned_%04d.png"

        weights = " ".join(["1"] * n)
        dst.parent.mkdir(parents=True, exist_ok=True)
        out_abs = dst.resolve()
        vf = f"tmix=frames={n}:weights={weights},select='eq(n,{n - 1})'"
        _run(
            [ffmpeg, "-y", "-hide_banner", "-i", src_arg, "-vf", vf, "-frames:v", "1", "-update", "1", str(out_abs)],
            cwd=tmp,
        )


def enhance_video(src: Path, dst: Path, shakiness: int = 5, smoothing: int = 12, q_crf: int = 18) -> None:
    """Run 2-pass vidstab stabilization + mild spatial/temporal NR on DSC-W730 MP4."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise FileNotFoundError("ffmpeg executable not found on PATH")

    with tempfile.TemporaryDirectory(prefix="w730_vid_") as td:
        tmp = Path(td)
        src_abs = src.resolve()
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst_abs = dst.resolve()

        _run(
            [ffmpeg, "-y", "-hide_banner", "-i", str(src_abs), "-vf", f"vidstabdetect=shakiness={shakiness}:accuracy=15:result=vid.trf", "-f", "null", "-"],
            cwd=tmp,
        )
        vf = f"vidstabtransform=input=vid.trf:smoothing={smoothing}:optzoom=1,hqdn3d=1.5:1.5:3:3,unsharp=3:3:0.35:3:3:0.0"
        _run(
            [ffmpeg, "-y", "-hide_banner", "-i", str(src_abs), "-vf", vf, "-c:v", "libx264", "-preset", "medium", "-crf", str(q_crf), "-pix_fmt", "yuv420p", "-c:a", "copy", str(dst_abs)],
            cwd=tmp,
        )


def run_self_test() -> None:
    ffmpeg = shutil.which("ffmpeg")
    assert ffmpeg, "ffmpeg required for self-test"
    with tempfile.TemporaryDirectory(prefix="w730_s10test_") as td:
        tmp = Path(td)
        # 1) preview extraction test using synthetic MPF dual-JPEG
        sof0 = b"\xff\xc0\x00\x0b\x08\x00\x01\x00\x01\x01\x01\x11\x00"
        sos = b"\xff\xda\x00\x08\x01\x01\x00\x00\x3f\x00\xaa\xff\x00\xbb"
        j1 = b"\xff\xd8" + sof0 + sos + b"\xff\xd9"
        j2 = b"\xff\xd8" + sof0 + sos + b"\xff\xd9"
        mpf = tmp / "mpf.jpg"
        mpf.write_bytes(j1 + j2)
        prev = tmp / "prev.jpg"
        sz = extract_preview(mpf, prev)
        assert sz == len(j2) and prev.read_bytes() == j2

        # 2) stack-burst test on 3 synthetic 64x64 PNGs
        frames = []
        for i in range(3):
            f = tmp / f"f{i}.png"
            _run([ffmpeg, "-y", "-hide_banner", "-f", "lavfi", "-i", f"color=c=gray:s=64x64:d=0.1,noise=alls=10:allf=t+u:c0_seed={i+1}", "-frames:v", "1", "-update", "1", str(f)])
            frames.append(f)
        stacked = tmp / "stacked.png"
        stack_burst(frames, stacked, align=True)
        assert stacked.exists() and stacked.stat().st_size > 100

        # 3) enhance-video test on synthetic 0.4s clip
        v_in = tmp / "in.mp4"
        v_out = tmp / "out.mp4"
        _run([ffmpeg, "-y", "-hide_banner", "-f", "lavfi", "-i", "testsrc=size=128x72:rate=30:duration=0.4", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(v_in)])
        enhance_video(v_in, v_out, smoothing=3)
        assert v_out.exists() and v_out.stat().st_size > 500
    print("self-test passed")


def main() -> int:
    ap = argparse.ArgumentParser(description="Stage 10 non-invasive enhancement toolkit for Sony DSC-W730.")
    ap.add_argument("--test", action="store_true", help="Run self-test and exit.")
    sub = ap.add_subparsers(dest="cmd")

    p_prev = sub.add_parser("preview", help="Extract lossless MPImage2 preview from MPF JPEG.")
    p_prev.add_argument("src", type=Path)
    p_prev.add_argument("dst", type=Path)

    p_stk = sub.add_parser("stack-burst", help="Align and average N burst stills.")
    p_stk.add_argument("dst", type=Path)
    p_stk.add_argument("inputs", nargs="+", type=Path)
    p_stk.add_argument("--no-align", action="store_true")

    p_vid = sub.add_parser("enhance-video", help="Stabilize and lightly denoise DSC-W730 MP4.")
    p_vid.add_argument("src", type=Path)
    p_vid.add_argument("dst", type=Path)
    p_vid.add_argument("--smoothing", type=int, default=12)

    args = ap.parse_args()
    if args.test:
        run_self_test()
        return 0
    if args.cmd == "preview":
        sz = extract_preview(args.src, args.dst)
        print(f"Extracted MPImage2 ({sz} bytes) -> {args.dst}")
        return 0
    if args.cmd == "stack-burst":
        stack_burst(args.inputs, args.dst, align=not args.no_align)
        print(f"Stacked {len(args.inputs)} frames -> {args.dst}")
        return 0
    if args.cmd == "enhance-video":
        enhance_video(args.src, args.dst, smoothing=args.smoothing)
        print(f"Enhanced video -> {args.dst}")
        return 0

    ap.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
