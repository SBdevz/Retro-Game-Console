import time
from micropython import const

_SWRESET = const(0x01)
_SLPOUT = const(0x11)
_COLMOD = const(0x3A)
_MADCTL = const(0x36)
_CASET = const(0x2A)
_PASET = const(0x2B)
_RAMWR = const(0x2C)
_DISPON = const(0x29)


def color565(r, g, b):
    return ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)


class Display:
    def __init__(self, spi, cs, dc, rst=None, width=240, height=320, rotate=0):
        self.spi = spi
        self.cs = cs
        self.dc = dc
        self.rst = rst
        self.rotate = rotate % 360

        if self.rotate in (90, 270):
            self.width = height
            self.height = width
        else:
            self.width = width
            self.height = height

        self.cs.init(self.cs.OUT, value=1)
        self.dc.init(self.dc.OUT, value=0)
        if self.rst is not None:
            self.rst.init(self.rst.OUT, value=1)
            self.rst.value(0)
            time.sleep_ms(20)
            self.rst.value(1)
            time.sleep_ms(120)

        self._write_cmd(_SWRESET)
        time.sleep_ms(150)
        self._write_cmd(_SLPOUT)
        time.sleep_ms(120)
        self._write_cmd(_COLMOD, b"\x55")

        madctl = {
            0: 0x48,
            90: 0x28,
            180: 0x88,
            270: 0xE8,
        }.get(self.rotate, 0x48)
        self._write_cmd(_MADCTL, bytes([madctl]))
        self._write_cmd(_DISPON)
        time.sleep_ms(20)

    def _write_cmd(self, cmd, data=None):
        self.cs.value(0)
        self.dc.value(0)
        self.spi.write(bytes([cmd]))
        if data is not None:
            self.dc.value(1)
            self.spi.write(data)
        self.cs.value(1)

    def _set_window(self, x0, y0, x1, y1):
        self._write_cmd(_CASET, bytes([x0 >> 8, x0 & 0xFF, x1 >> 8, x1 & 0xFF]))
        self._write_cmd(_PASET, bytes([y0 >> 8, y0 & 0xFF, y1 >> 8, y1 & 0xFF]))
        self._write_cmd(_RAMWR)

    def fill_rectangle(self, x, y, w, h, color):
        if w <= 0 or h <= 0 or x >= self.width or y >= self.height:
            return
        if x < 0:
            w += x
            x = 0
        if y < 0:
            h += y
            y = 0
        if x + w > self.width:
            w = self.width - x
        if y + h > self.height:
            h = self.height - y
        if w <= 0 or h <= 0:
            return

        self._set_window(x, y, x + w - 1, y + h - 1)
        pixel_bytes = color.to_bytes(2, "big")
        chunk = pixel_bytes * min(w * h, 512)
        remaining = w * h

        self.cs.value(0)
        self.dc.value(1)
        chunk_pixels = len(chunk) // 2
        while remaining > 0:
            count = min(remaining, chunk_pixels)
            if count == chunk_pixels:
                self.spi.write(chunk)
            else:
                self.spi.write(pixel_bytes * count)
            remaining -= count
        self.cs.value(1)

    def clear(self, color=0):
        self.fill_rectangle(0, 0, self.width, self.height, color)