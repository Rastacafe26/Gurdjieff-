"""ATR ve onaylı (repaint etmeyen) pivot tespiti."""
import numpy as np


def atr(h, l, c, n):
    """Wilder ATR. i. değer yalnızca 0..i barlarını kullanır."""
    pc = np.concatenate(([c[0]], c[:-1]))
    tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc)))
    out = np.empty_like(tr)
    out[0] = tr[0]
    a = 1.0 / n
    for i in range(1, len(tr)):
        out[i] = out[i - 1] + a * (tr[i] - out[i - 1])
    return out


def pivotlar(h, l, sol, sag):
    """i. bar pivot ise True. DİKKAT: i'deki pivot ancak i+sag barında
    bilinebilir. Motor bu dizileri yalnızca t = i+sag anında okur."""
    n = len(h)
    ph = np.zeros(n, bool)
    pl = np.zeros(n, bool)
    for i in range(sol, n - sag):
        if h[i] > h[i - sol:i].max() and h[i] >= h[i + 1:i + sag + 1].max():
            ph[i] = True
        if l[i] < l[i - sol:i].min() and l[i] <= l[i + 1:i + sag + 1].min():
            pl[i] = True
    return ph, pl
