"""Family-specific construction details for counters, key strokes and terminals."""

from .ink import box, circle, cut, polygon, merge


def eyes(kind, outer, inner, x, y, w, h, sw, sh):
    """Counter and enclosure recipes. All retain the baseline and stem center."""
    u = x + w
    v = y + h
    a = min(w, h)
    m = x + w * 0.5
    n = y + h * 0.5
    k = min(sw, sh) * 0.60
    if kind == "stair":
        z = min(a * 0.24, k)
        outer = polygon(
            (x, y),
            (x, v - z),
            (x + z, v - z),
            (x + z, v),
            (u, v),
            (u, y + z),
            (u - z, y + z),
            (u - z, y),
        )
    elif kind == "window":
        outer = polygon((x, y), (x, v - sh * 0.88), (m, v), (u, v - sh * 0.88), (u, y))
        inner = polygon(
            (x + sw, y + sh),
            (x + sw, v - sh * 1.18),
            (m, v - 0.83 * sh),
            (u - sw, v - sh * 1.18),
            (u - sw, y + sh),
        )
    elif kind in ("bridge", "screen", "rails"):
        z = min(a * 0.32, sw * 0.92)
        if kind == "bridge":
            outer = polygon((x, y), (x, v - z), (x + z, v), (u - z, v), (u, v - z), (u, y))
        elif kind == "rails":
            outer = merge(box(x, y, w, h, min(w, h) * 0.4), box(x, y, w, h * 0.5))
        else:
            outer = box(x, y, w, h, a * 0.13)
            inner = box(x + sw, y + sh, w - 2 * sw, h - 2 * sh, 0.07 * a)
            for ax in (x + k * 0.68, u - k * 0.68):
                for ay in (0.28, 0.54, 0.80):
                    outer = cut(outer, box(ax - 0.22 * k, y + h * ay - 0.17 * k, 0.44 * k, 0.34 * k))
    elif kind in ("anvil", "alley", "facet", "sand", "circuit"):
        q = min(a * 0.31, k * 1.7)
        if kind == "anvil":
            q = a * 0.39
            outer = box(x, y, w, h, q, True)
            inner = polygon((m, v - sh * 0.8), (x + 0.87 * sw, n), (m, y + sh * 0.8), (u - 0.87 * sw, n))
        elif kind == "alley":
            outer = polygon((x, y), (x, v - q), (x + q, v), (u, v), (u, y + q), (u - q, y))
            inner = box(x + sw, y + sh, w - 2 * sw, h - 2 * sh, 0.12 * a, True)
        elif kind == "facet":
            outer = polygon((x, y + q), (x, v - q), (m, v), (u, v - q), (u, y + q), (m, y))
        elif kind == "sand":
            outer = polygon((x, y), (x, v - 0.28 * a), (m, v), (u, v - 0.28 * a), (u, y))
            top = max(0.27 * a, sh)
            inner = box(x + sw, y + sh, w - 2 * sw, h - sh - top)
        else:
            outer = polygon((x, y + q), (x, v), (u - q, v), (u, v - q), (u, y), (x + q, y))
            inner = box(x + sw, y + sh, w - 2 * sw, h - 2 * sh, 0.10 * a, True)
    elif kind in ("lens", "ivy", "scale", "planet"):
        if kind == "lens":
            outer = box(x, y, w, h, min(w, h) * 0.5)
            inner = circle(m, n, min(w - 2 * sw, h - 2 * sh) * 0.46)
        elif kind == "ivy":
            outer = polygon((x, y), (x, v, u, v), (u, y, x, y))
            inner = polygon(
                (x + sw, y + sh), (x + sw, v - sh, u - sw, v - sh), (u - sw, y + sh, x + sw, y + sh)
            )
        elif kind == "scale":
            outer = merge(
                outer,
                polygon(
                    (x + 0.17 * w, v - 0.21 * h),
                    (x + 0.28 * w, v + 0.13 * h),
                    (x + 0.45 * w, v - 0.18 * h),
                ),
            )
        elif kind == "planet":
            inner = circle(m, n, min(w - 2 * sw, h - 2 * sh) * 0.54)
    elif kind == "tread":
        for i in (0.34, 0.62):
            outer = cut(
                outer,
                polygon(
                    (x + w * i, v + 1),
                    (x + w * i + 0.42 * k, v + 1),
                    (x + w * i, v - k * 0.65),
                    (x + w * i - 0.42 * k, v - k * 0.65),
                ),
            )
    elif kind == "visor":
        inner = box(x + sw * 0.94, y + sh * 1.09, w - 1.88 * sw, h - 2.12 * sh)
    elif kind == "stamp":
        outer = polygon(
            (x, y + 0.41 * k), (x, v), (u - 0.87 * k, v), (u, v - 0.87 * k), (u, y), (x + 0.41 * k, y)
        )
    return outer, inner


def incisions(kind, path, s, w, H, A, left, right):
    """Inline channels stop before the outer edges of freestanding letters."""
    m, n = path.bounds[0], path.bounds[2]
    if kind == "parallel":
        a = m - 2 if left else m + 0.21 * s
        b = n + 2 if right else n - 0.21 * s
        path = cut(path, box(a, s * 0.40, b - a, s * 0.20))
    elif kind == "streak" and w > 480:
        path = cut(path, box(w * 0.16, s * 0.42, w * 0.69, s * 0.14))
    elif kind == "press":
        # Short, interrupted print lines share a register across letters.
        for i, y in enumerate([s * 0.31, s * 0.48, H * 0.68, H * 0.81]):
            path = cut(path, box(m - 1, y, (n - m) * (0.68 if i % 2 else 0.83), max(10, s * 0.06)))
    elif kind == "wing" and w > 455:
        path = cut(path, box(w * 0.24, s * 0.43, w * 0.61, s * 0.15, 0.07 * s))
    elif kind == "alley" and w > 340:
        path = cut(
            path, polygon((w * 0.19, -1), (w * 0.32, -1), (w * 0.42, 0.38 * s), (w * 0.29, 0.38 * s))
        )
    elif kind == "runway" and w > 370:
        path = cut(path, box(0.24 * w, 0.22 * s, 0.47 * w, 0.12 * s, 0.05 * s))
    return path
