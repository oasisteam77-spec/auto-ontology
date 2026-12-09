#!/usr/bin/env python3
"""Daily apple image generation pipeline.

Strictly conforms to the ontology SSOT defined in:
- ontology/core.ttl
- ontology/domains/daily-apple-image.ttl

Relations:
    ScheduleTrigger --(triggers)--> ImageGenerator
    ImageGenerator  --(produces)--> AppleImage
    AppleImage      --(savedTo)-->  StorageDirectory

The image is rendered locally in pure Python (zlib + struct PNG encoder), so it
needs no third-party packages or external API keys and runs reliably under
launchd. A ``jpg`` format is produced by converting the PNG with macOS ``sips``.
"""

from __future__ import annotations

import argparse
import logging
import math
import os
import struct
import subprocess
import sys
import tempfile
import zlib
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
LOG_FILE = REPO_ROOT / "logs" / "apple_generator.log"
DEFAULT_STORAGE_PATH = "/Users/han/Downloads"
SUPPORTED_FORMATS = ("png", "jpg")

logger = logging.getLogger("apple_generator")


# =============================================================================
# Ontology classes (ex:StorageDirectory, ex:AppleImage, ex:ImageGenerator,
# ex:ScheduleTrigger)
# =============================================================================


@dataclass
class StorageDirectory:
    """생성된 이미지가 저장되는 대상 로컬 디렉토리 (ex:StorageDirectory)."""

    path: str = DEFAULT_STORAGE_PATH

    def __post_init__(self) -> None:
        if not isinstance(self.path, str) or not os.path.isabs(self.path):
            raise ValueError(f"StorageDirectory.path must be an absolute path: {self.path!r}")

    def ensure_writable(self) -> None:
        """쓰기 권한 보장 (비즈니스 규칙)."""
        directory = Path(self.path)
        if not directory.is_dir():
            raise FileNotFoundError(f"StorageDirectory.path does not exist: {self.path}")
        if not os.access(directory, os.W_OK):
            raise PermissionError(f"StorageDirectory.path is not writable: {self.path}")


@dataclass
class AppleImage:
    """생성되어 파일 시스템에 저장되는 결과 이미지 파일 (ex:AppleImage)."""

    fileName: str
    savedTo: StorageDirectory
    format: str = "png"

    def __post_init__(self) -> None:
        if self.format not in SUPPORTED_FORMATS:
            raise ValueError(f"AppleImage.format must be one of {SUPPORTED_FORMATS}: {self.format!r}")
        if not self.fileName.endswith(f".{self.format}"):
            raise ValueError(f"AppleImage.fileName must end with .{self.format}: {self.fileName!r}")

    @classmethod
    def for_date(cls, run_date: date, savedTo: StorageDirectory, format: str = "png") -> "AppleImage":
        """실행 날짜(YYYYMMDD)를 포함한 파일명으로 생성 (덮어쓰기 방지)."""
        return cls(fileName=f"apple_{run_date:%Y%m%d}.{format}", savedTo=savedTo, format=format)

    @property
    def full_path(self) -> Path:
        return Path(self.savedTo.path) / self.fileName


@dataclass
class ImageGenerator:
    """사과 이미지를 생성하는 실행 모듈 (ex:ImageGenerator)."""

    promptOrSpec: str = "red apple with brown stem and green leaf, soft studio shading, cream background, 512x512"
    size: int = 512
    supersample: int = 2
    produces: list[AppleImage] = field(default_factory=list)

    def generate(self, image: AppleImage) -> AppleImage:
        """AppleImage를 렌더링하여 StorageDirectory에 저장 (produces / savedTo)."""
        image.savedTo.ensure_writable()
        target = image.full_path
        if target.exists():
            raise FileExistsError(f"AppleImage already exists, refusing to overwrite: {target}")

        png_bytes = encode_png(render_apple(self.size, self.supersample), self.size, self.size)
        if image.format == "png":
            _atomic_write(target, png_bytes)
        else:
            _write_jpg_via_sips(target, png_bytes)

        self.produces.append(image)
        return image


@dataclass
class ScheduleTrigger:
    """매일 지정 시각에 ImageGenerator를 실행하는 스케줄러 설정 (ex:ScheduleTrigger)."""

    triggers: ImageGenerator
    scheduleTime: dict = field(default_factory=lambda: {"Hour": 8, "Minute": 0})

    def __post_init__(self) -> None:
        hour, minute = self.scheduleTime.get("Hour"), self.scheduleTime.get("Minute")
        if not (isinstance(hour, int) and 0 <= hour <= 23 and isinstance(minute, int) and 0 <= minute <= 59):
            raise ValueError(f"ScheduleTrigger.scheduleTime is invalid: {self.scheduleTime!r}")

    def fire(self, image: AppleImage) -> AppleImage:
        """ScheduleTrigger --(triggers)--> ImageGenerator."""
        return self.triggers.generate(image)


# =============================================================================
# Rendering (pure Python)
# =============================================================================


def _clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else hi if v > hi else v


def _smooth(edge0: float, edge1: float, x: float) -> float:
    t = _clamp((x - edge0) / (edge1 - edge0))
    return t * t * (3 - 2 * t)


def _mix(a: tuple, b: tuple, t: float) -> tuple:
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


def _sample(x: float, y: float) -> tuple:
    """Return RGB (0..1 floats) for normalized coordinates x, y in [0, 1]."""
    # Background: warm cream vertical gradient with a soft vignette.
    bg = _mix((1.0, 0.97, 0.90), (0.96, 0.89, 0.78), y)
    vignette = 1.0 - 0.18 * ((x - 0.5) ** 2 + (y - 0.5) ** 2) * 2
    color = (bg[0] * vignette, bg[1] * vignette, bg[2] * vignette)

    # Ground shadow under the apple.
    sd = ((x - 0.5) / 0.30) ** 2 + ((y - 0.86) / 0.045) ** 2
    if sd < 1.0:
        color = _mix(color, (0.55, 0.45, 0.38), 0.45 * (1.0 - sd) ** 1.5)

    # Apple body: union of two overlapping circles (classic apple silhouette),
    # with a dimple at the top where the stem sits.
    cx, cy = 0.5, 0.56
    r = 0.27
    dl = math.hypot(x - (cx - 0.07), (y - cy) / 1.12) / r
    dr = math.hypot(x - (cx + 0.07), (y - cy) / 1.12) / r
    d_body = min(dl, dr)
    dimple = math.hypot(x - cx, (y - (cy - 0.315)) / 1.6) / 0.05
    dimple_bottom = math.hypot(x - cx, (y - (cy + 0.31)) / 1.5) / 0.03
    inside_body = d_body < 1.0 and dimple > 1.0 and dimple_bottom > 1.0

    if inside_body:
        # Diffuse shading from a light at the upper-left.
        nx = (x - cx) / (r * 1.25)
        ny = (y - cy) / (r * 1.25)
        nz = math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx + ny * ny)))
        lx, ly, lz = -0.45, -0.55, 0.70
        diffuse = _clamp(nx * lx + ny * ly + nz * lz)
        base = _mix((0.45, 0.02, 0.05), (0.90, 0.10, 0.12), diffuse)
        # Subtle yellow blush near the top.
        blush = _smooth(0.25, 0.0, y - (cy - 0.27)) * 0.25
        base = _mix(base, (0.95, 0.65, 0.20), blush)
        # Vertical streaks for texture.
        streak = 0.02 * math.sin((x - cx) * 90.0 + math.sin(y * 20.0) * 1.5)
        base = (base[0] * (1 + streak), base[1], base[2])
        # Rim darkening near the silhouette edge.
        base = _mix(base, (0.30, 0.0, 0.03), _smooth(0.82, 1.0, d_body) * 0.6)
        # Specular highlight.
        hd = math.hypot((x - (cx - 0.12)) / 0.055, (y - (cy - 0.10)) / 0.085)
        base = _mix(base, (1.0, 0.95, 0.95), _smooth(1.0, 0.0, hd) * 0.85)
        color = base

    # Stem: a slightly curved brown band.
    sy0, sy1 = cy - 0.40, cy - 0.23
    if sy0 <= y <= sy1:
        t = (y - sy0) / (sy1 - sy0)
        stem_x = cx + 0.025 * (1 - t) ** 2
        half_w = 0.010 + 0.006 * t
        if abs(x - stem_x) < half_w:
            shade = 0.75 + 0.25 * (1 - abs(x - stem_x) / half_w)
            color = (0.40 * shade, 0.24 * shade, 0.10 * shade)

    # Leaf: rotated ellipse with a midrib.
    lcx, lcy, ang = cx + 0.09, cy - 0.36, -0.55
    ca, sa = math.cos(ang), math.sin(ang)
    u = (x - lcx) * ca - (y - lcy) * sa
    v = (x - lcx) * sa + (y - lcy) * ca
    ld = (u / 0.085) ** 2 + (v / 0.035) ** 2
    if ld < 1.0:
        leaf = _mix((0.12, 0.45, 0.12), (0.40, 0.75, 0.25), _clamp(0.5 - v / 0.07))
        if abs(v) < 0.0025 and abs(u) < 0.08:
            leaf = _mix(leaf, (0.75, 0.90, 0.55), 0.7)
        color = leaf

    return color


def render_apple(size: int, supersample: int = 2) -> bytearray:
    """Render an RGB apple image with supersampling anti-aliasing."""
    rows = bytearray()
    ss = max(1, supersample)
    inv = 1.0 / (size * ss)
    weight = 1.0 / (ss * ss)
    for py in range(size):
        rows.append(0)  # PNG filter type: None
        for px in range(size):
            r = g = b = 0.0
            for sy in range(ss):
                y = (py * ss + sy + 0.5) * inv
                for sx in range(ss):
                    c = _sample((px * ss + sx + 0.5) * inv, y)
                    r += c[0]
                    g += c[1]
                    b += c[2]
            rows += bytes((
                int(_clamp(r * weight) * 255 + 0.5),
                int(_clamp(g * weight) * 255 + 0.5),
                int(_clamp(b * weight) * 255 + 0.5),
            ))
    return rows


def encode_png(raw: bytes, width: int, height: int) -> bytes:
    """Encode filtered RGB scanlines as a PNG file."""

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b"")


def _atomic_write(target: Path, data: bytes) -> None:
    fd, tmp = tempfile.mkstemp(dir=target.parent, prefix=".apple_", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
        os.replace(tmp, target)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def _write_jpg_via_sips(target: Path, png_bytes: bytes) -> None:
    with tempfile.TemporaryDirectory() as tmpdir:
        src = Path(tmpdir) / "apple.png"
        out = Path(tmpdir) / "apple.jpg"
        src.write_bytes(png_bytes)
        subprocess.run(
            ["/usr/bin/sips", "-s", "format", "jpeg", str(src), "--out", str(out)],
            check=True, capture_output=True, text=True,
        )
        _atomic_write(target, out.read_bytes())


# =============================================================================
# Entry point
# =============================================================================


def _setup_logging() -> None:
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))
    logger.setLevel(logging.INFO)
    logger.addHandler(handler)
    logger.addHandler(logging.StreamHandler(sys.stderr))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate the daily apple image.")
    parser.add_argument("--path", default=DEFAULT_STORAGE_PATH, help="StorageDirectory.path")
    parser.add_argument("--format", default="png", choices=SUPPORTED_FORMATS, help="AppleImage.format")
    args = parser.parse_args(argv)

    _setup_logging()
    try:
        storage = StorageDirectory(path=args.path)
        image = AppleImage.for_date(date.today(), savedTo=storage, format=args.format)
        trigger = ScheduleTrigger(triggers=ImageGenerator())
        logger.info("Run started: fileName=%s savedTo=%s scheduleTime=%s",
                    image.fileName, storage.path, trigger.scheduleTime)
        trigger.fire(image)
    except FileExistsError as exc:
        logger.warning("Skipped: %s", exc)
        return 0
    except Exception:
        logger.exception("Apple image generation failed")
        return 1
    logger.info("Run succeeded: %s (%d bytes)", image.full_path, image.full_path.stat().st_size)
    return 0


if __name__ == "__main__":
    sys.exit(main())
