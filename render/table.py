import unicodedata

# Emoji render as double-width in terminals even though they're a single
# codepoint, so plain len()-based padding misaligns columns that contain them.
EMOJI_RANGES = ((0x1F300, 0x1FAFF), (0x2600, 0x27BF))


def char_width(ch):
    if any(lo <= ord(ch) <= hi for lo, hi in EMOJI_RANGES):
        return 2
    return 2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1


def display_width(s):
    return sum(char_width(c) for c in s)


def pad(s, width):
    return s + " " * (width - display_width(s))


def hline(widths, left="+", mid="+", right="+", fill="-"):
    return left + mid.join(fill * (w + 2) for w in widths) + right


def row(cells, widths, vertical="|", outer=None):
    outer = outer or vertical
    parts = [f" {pad(c, w)} " for c, w in zip(cells, widths)]
    return outer + vertical.join(parts) + outer


def table_width(widths):
    return sum(widths) + 3 * len(widths) + 1


def widen_evenly(widths, target_width):
    extra = target_width - table_width(widths)
    if extra <= 0:
        return widths
    n = len(widths)
    share, remainder = divmod(extra, n)
    return [w + share + (1 if i < remainder else 0) for i, w in enumerate(widths)]


def boxed(text, width, vertical="|"):
    return vertical + pad(f" {text}", width - 2) + vertical
