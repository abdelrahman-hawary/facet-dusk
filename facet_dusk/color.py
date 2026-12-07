"""Pure photometric and perceptual OKLCH / CIELAB / WCAG color math."""

from __future__ import annotations

from functools import lru_cache
import math
import re

ANSI_SLOT_NAMES: tuple[str, ...] = (
    "Black",
    "Red",
    "Green",
    "Yellow",
    "Blue",
    "Magenta",
    "Cyan",
    "White",
    "Bright Black",
    "Bright Red",
    "Bright Green",
    "Bright Yellow",
    "Bright Blue",
    "Bright Magenta",
    "Bright Cyan",
    "Bright White",
)


def norm_hex(value: str) -> str:
    """Validate and normalize a `#RRGGBB` hex string to uppercase."""
    h = value.strip().upper()
    if not re.fullmatch(r"#[0-9A-F]{6}", h):
        raise ValueError(f"Expected #RRGGBB hex color, got {value!r}")
    return h


def hex_to_rgb(value: str) -> tuple[int, int, int]:
    """Convert `#RRGGBB` into an `(r, g, b)` integer tuple."""
    h = norm_hex(value)
    return int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)


def rgb_to_hex(r: int, g: int, b: int) -> str:
    """Convert 8-bit integer channels `(r, g, b)` to `#RRGGBB`."""
    for channel in (r, g, b):
        if not 0 <= channel <= 255:
            raise ValueError(f"RGB channel out of range 0..255: {channel}")
    return f"#{r:02X}{g:02X}{b:02X}"


def rgb_csv(value: str) -> str:
    """Format `#RRGGBB` as `r,g,b` for INI-based consumers such as Konsole."""
    r, g, b = hex_to_rgb(value)
    return f"{r},{g},{b}"


def mix_srgb(fg: str, bg: str, weight: float) -> str:
    """Linearly blend `weight` of `fg` into `1 - weight` of `bg` in 8-bit sRGB."""
    if not 0.0 <= weight <= 1.0:
        raise ValueError(f"Mix weight must be in [0, 1], got {weight}")
    rf, gf, bf = hex_to_rgb(fg)
    rb, gb, bb = hex_to_rgb(bg)
    return rgb_to_hex(
        int(round(rb + (rf - rb) * weight)),
        int(round(gb + (gf - gb) * weight)),
        int(round(bb + (bf - bb) * weight)),
    )


def fg_truecolor(value: str) -> str:
    """Return an SGR 24-bit foreground parameter (`38;2;r;g;b`)."""
    r, g, b = hex_to_rgb(value)
    return f"38;2;{r};{g};{b}"


def bg_truecolor(value: str) -> str:
    """Return an SGR 24-bit background parameter (`48;2;r;g;b`)."""
    r, g, b = hex_to_rgb(value)
    return f"48;2;{r};{g};{b}"


def _srgb_channel_to_linear(c: int) -> float:
    x = c / 255.0
    return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4


def relative_luminance(value: str) -> float:
    """Compute WCAG 2.1 relative luminance for `#RRGGBB`."""
    r, g, b = (_srgb_channel_to_linear(c) for c in hex_to_rgb(value))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def wcag_contrast(a: str, b: str) -> float:
    """Compute WCAG 2.1 contrast ratio (>= 1.0) between two `#RRGGBB` colors."""
    la, lb = relative_luminance(a), relative_luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def srgb_to_oklab(value: str) -> tuple[float, float, float]:
    """Convert `#RRGGBB` into OKLab `(L, a, b)`."""
    r, g, b = (_srgb_channel_to_linear(c) for c in hex_to_rgb(value))
    l_ = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1.0 / 3.0)
    m_ = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1.0 / 3.0)
    s_ = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1.0 / 3.0)
    l_val = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    a_val = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    b_val = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_
    return l_val, a_val, b_val


def srgb_to_oklch(value: str) -> tuple[float, float, float]:
    """Convert `#RRGGBB` into OKLCH `(L, C, h_deg)`."""
    l_val, a_val, b_val = srgb_to_oklab(value)
    chroma = math.hypot(a_val, b_val)
    hue = math.degrees(math.atan2(b_val, a_val)) % 360.0
    return l_val, chroma, hue


def _oklch_to_srgb(lightness: float, chroma: float, hue: float) -> tuple[float, float, float]:
    """Convert OKLCH into gamma-encoded sRGB channels in 0..1, unclipped."""
    a_val, b_val = chroma * math.cos(math.radians(hue)), chroma * math.sin(math.radians(hue))
    l_ = (lightness + 0.3963377774 * a_val + 0.2158037573 * b_val) ** 3
    m_ = (lightness - 0.1055613458 * a_val - 0.0638541728 * b_val) ** 3
    s_ = (lightness - 0.0894841775 * a_val - 1.2914855480 * b_val) ** 3
    linear = (
        4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_,
        -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_,
        -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_,
    )
    encode = lambda c: 12.92 * c if c <= 0.0031308 else 1.055 * math.copysign(abs(c) ** (1 / 2.4), c) - 0.055
    return tuple(encode(c) for c in linear)  # type: ignore[return-value]


def oklch_to_hex(lightness: float, chroma: float, hue: float) -> str:
    """Convert OKLCH into `#RRGGBB`, clipping channels that fall outside sRGB."""
    return rgb_to_hex(*(round(min(1.0, max(0.0, c)) * 255) for c in _oklch_to_srgb(lightness, chroma, hue)))


def max_srgb_chroma(lightness: float, hue: float) -> float:
    """Largest OKLCH chroma that sRGB can show at this lightness and hue."""
    lo, hi = 0.0, 0.4
    for _ in range(32):
        mid = (lo + hi) / 2
        if all(-1e-9 <= c <= 1 + 1e-9 for c in _oklch_to_srgb(lightness, mid, hue)):
            lo = mid
        else:
            hi = mid
    return lo


def relative_chroma(value: str) -> float:
    """Chroma as a share of the most sRGB allows at the color's lightness and hue: 0 is gray."""
    lightness, chroma, hue = srgb_to_oklch(value)
    limit = max_srgb_chroma(lightness, hue)
    return chroma / limit if limit > 0 else 0.0


def delta_e_ok(a: str, b: str) -> float:
    """Perceptual OKLab Euclidean distance scaled by 100 (JND ~ 2.0)."""
    la, aa, ba = srgb_to_oklab(a)
    lb, ab, bb = srgb_to_oklab(b)
    return math.sqrt((la - lb) ** 2 + (aa - ab) ** 2 + (ba - bb) ** 2) * 100.0


def cielab(value: str) -> tuple[float, float, float]:
    """Convert `#RRGGBB` to CIELAB `(L*, a*, b*)` (D65) for xterm-256 matching."""
    r, g, b = (_srgb_channel_to_linear(c) for c in hex_to_rgb(value))
    x = (0.4124564 * r + 0.3575761 * g + 0.1804375 * b) / 0.95047
    y = 0.2126729 * r + 0.7151522 * g + 0.0721750 * b
    z = (0.0193339 * r + 0.1191920 * g + 0.9503041 * b) / 1.08883
    f = lambda t: t ** (1.0 / 3.0) if t > 0.008856 else 7.787 * t + 16.0 / 116.0
    fx, fy, fz = f(x), f(y), f(z)
    return 116.0 * fy - 16.0, 500.0 * (fx - fy), 200.0 * (fy - fz)


def _xterm256_table() -> dict[int, str]:
    steps = (0, 95, 135, 175, 215, 255)
    table: dict[int, str] = {}
    for i in range(216):
        table[16 + i] = rgb_to_hex(steps[i // 36], steps[(i // 6) % 6], steps[i % 6])
    for i in range(24):
        v = 8 + 10 * i
        table[232 + i] = rgb_to_hex(v, v, v)
    return table


_XTERM256_TABLE = _xterm256_table()


@lru_cache(maxsize=512)
def nearest_xterm256(value: str) -> tuple[int, str]:
    """Return `(index, hex)` of the closest xterm 16..255 entry using CIELAB."""
    r, g, b = hex_to_rgb(value)
    chroma = max(r, g, b) - min(r, g, b)
    target = cielab(value)
    best: tuple[float, int, str] | None = None
    for idx, candidate in _XTERM256_TABLE.items():
        if chroma > 24 and idx >= 232:
            continue
        lc = cielab(candidate)
        dist = sum((target[i] - lc[i]) ** 2 for i in range(3))
        if best is None or dist < best[0]:
            best = (dist, idx, candidate)
    assert best is not None
    return best[1], best[2]
