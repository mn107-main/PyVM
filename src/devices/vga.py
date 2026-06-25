import struct

VGA_TEXT_WIDTH = 80
VGA_TEXT_HEIGHT = 25
VGA_GFX_WIDTH = 320
VGA_GFX_HEIGHT = 200

COLORS_16 = [
    (0, 0, 0), (0, 0, 170), (0, 170, 0), (0, 170, 170),
    (170, 0, 0), (170, 0, 170), (170, 85, 0), (170, 170, 170),
    (85, 85, 85), (85, 85, 255), (85, 255, 85), (85, 255, 255),
    (255, 85, 85), (255, 85, 255), (255, 255, 85), (255, 255, 255),
]

VGA_FONT = [bytearray(8) for _ in range(256)]
for ch in range(256):
    for row in range(8):
        VGA_FONT[ch][row] = 0x00

def _font_for_ch(ch):
    bits = [0x00, 0x7E, 0x81, 0xBD, 0x81, 0xBD, 0x81, 0x7E]
    if ch == 32:
        bits = [0x00] * 8
    elif ch == ord('A'):
        bits = [0x00, 0x18, 0x24, 0x42, 0x7E, 0x42, 0x42, 0x00]
    elif ch == ord('B'):
        bits = [0x00, 0x7C, 0x42, 0x7C, 0x42, 0x42, 0x7C, 0x00]
    elif ch == ord('C'):
        bits = [0x00, 0x3C, 0x42, 0x40, 0x40, 0x42, 0x3C, 0x00]
    elif ch == ord('D'):
        bits = [0x00, 0x78, 0x44, 0x42, 0x42, 0x44, 0x78, 0x00]
    elif ch == ord('E'):
        bits = [0x00, 0x7E, 0x40, 0x7C, 0x40, 0x40, 0x7E, 0x00]
    elif ch == ord('F'):
        bits = [0x00, 0x7E, 0x40, 0x7C, 0x40, 0x40, 0x40, 0x00]
    elif ch == ord('G'):
        bits = [0x00, 0x3C, 0x42, 0x40, 0x4E, 0x42, 0x3C, 0x00]
    elif ch == ord('H'):
        bits = [0x00, 0x42, 0x42, 0x7E, 0x42, 0x42, 0x42, 0x00]
    elif ch == ord('I'):
        bits = [0x00, 0x7E, 0x18, 0x18, 0x18, 0x18, 0x7E, 0x00]
    elif ch == ord('J'):
        bits = [0x00, 0x3E, 0x0C, 0x0C, 0x0C, 0x4C, 0x38, 0x00]
    elif ch == ord('K'):
        bits = [0x00, 0x44, 0x48, 0x70, 0x48, 0x44, 0x42, 0x00]
    elif ch == ord('L'):
        bits = [0x00, 0x40, 0x40, 0x40, 0x40, 0x40, 0x7E, 0x00]
    elif ch == ord('M'):
        bits = [0x00, 0x42, 0x66, 0x5A, 0x42, 0x42, 0x42, 0x00]
    elif ch == ord('N'):
        bits = [0x00, 0x42, 0x62, 0x52, 0x4A, 0x46, 0x42, 0x00]
    elif ch == ord('O'):
        bits = [0x00, 0x3C, 0x42, 0x42, 0x42, 0x42, 0x3C, 0x00]
    elif ch == ord('P'):
        bits = [0x00, 0x7C, 0x42, 0x7C, 0x40, 0x40, 0x40, 0x00]
    elif ch == ord('Q'):
        bits = [0x00, 0x3C, 0x42, 0x42, 0x4A, 0x44, 0x3A, 0x00]
    elif ch == ord('R'):
        bits = [0x00, 0x7C, 0x42, 0x7C, 0x48, 0x44, 0x42, 0x00]
    elif ch == ord('S'):
        bits = [0x00, 0x3C, 0x42, 0x30, 0x0C, 0x42, 0x3C, 0x00]
    elif ch == ord('T'):
        bits = [0x00, 0x7E, 0x18, 0x18, 0x18, 0x18, 0x18, 0x00]
    elif ch == ord('U'):
        bits = [0x00, 0x42, 0x42, 0x42, 0x42, 0x42, 0x3C, 0x00]
    elif ch == ord('V'):
        bits = [0x00, 0x42, 0x42, 0x42, 0x42, 0x24, 0x18, 0x00]
    elif ch == ord('W'):
        bits = [0x00, 0x42, 0x42, 0x42, 0x5A, 0x66, 0x42, 0x00]
    elif ch == ord('X'):
        bits = [0x00, 0x42, 0x24, 0x18, 0x18, 0x24, 0x42, 0x00]
    elif ch == ord('Y'):
        bits = [0x00, 0x42, 0x24, 0x18, 0x18, 0x18, 0x18, 0x00]
    elif ch == ord('Z'):
        bits = [0x00, 0x7E, 0x04, 0x08, 0x10, 0x20, 0x7E, 0x00]
    elif ch == ord('0'):
        bits = [0x00, 0x3C, 0x46, 0x4A, 0x52, 0x62, 0x3C, 0x00]
    elif ch == ord('1'):
        bits = [0x00, 0x18, 0x28, 0x08, 0x08, 0x08, 0x3E, 0x00]
    elif ch == ord('2'):
        bits = [0x00, 0x3C, 0x42, 0x04, 0x18, 0x20, 0x7E, 0x00]
    elif ch == ord('3'):
        bits = [0x00, 0x3C, 0x42, 0x1C, 0x02, 0x42, 0x3C, 0x00]
    elif ch == ord('4'):
        bits = [0x00, 0x08, 0x18, 0x28, 0x48, 0x7E, 0x08, 0x00]
    elif ch == ord('5'):
        bits = [0x00, 0x7E, 0x40, 0x7C, 0x02, 0x42, 0x3C, 0x00]
    elif ch == ord('6'):
        bits = [0x00, 0x3C, 0x40, 0x7C, 0x42, 0x42, 0x3C, 0x00]
    elif ch == ord('7'):
        bits = [0x00, 0x7E, 0x04, 0x08, 0x10, 0x20, 0x20, 0x00]
    elif ch == ord('8'):
        bits = [0x00, 0x3C, 0x42, 0x3C, 0x42, 0x42, 0x3C, 0x00]
    elif ch == ord('9'):
        bits = [0x00, 0x3C, 0x42, 0x3E, 0x02, 0x42, 0x3C, 0x00]
    elif ch == ord('.'):
        bits = [0x00] * 8
        bits[6] = 0x18
    elif ch == ord(','):
        bits = [0x00] * 8
        bits[6] = 0x18
        bits[7] = 0x10
    elif ch == ord('!'):
        bits = [0x00, 0x18, 0x18, 0x18, 0x18, 0x00, 0x18, 0x00]
    elif ch == ord('?'):
        bits = [0x00, 0x3C, 0x42, 0x04, 0x08, 0x00, 0x08, 0x00]
    elif ch == ord(':'):
        bits = [0x00] * 8
        bits[2] = 0x18
        bits[5] = 0x18
    elif ch == ord(';'):
        bits = [0x00] * 8
        bits[2] = 0x18
        bits[5] = 0x18
        bits[6] = 0x10
    elif ch == ord('-'):
        bits = [0x00] * 8
        bits[3] = 0x7E
    elif ch == ord('='):
        bits = [0x00] * 8
        bits[2] = 0x7E
        bits[4] = 0x7E
    elif ch == ord('+'):
        bits = [0x00] * 8
        bits[3] = 0x18
        bits[2] = 0x7E
    elif ch == ord('/'):
        bits = [0x00, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x00]
    elif ch == ord('\\'):
        bits = [0x00, 0x40, 0x20, 0x10, 0x08, 0x04, 0x02, 0x00]
    elif ch == ord('|'):
        bits = [0x00, 0x18, 0x18, 0x18, 0x18, 0x18, 0x18, 0x00]
    elif ch == ord('"'):
        bits = [0x00, 0x24, 0x24, 0x00, 0x00, 0x00, 0x00, 0x00]
    elif ch == ord("'"):
        bits = [0x00, 0x18, 0x18, 0x00, 0x00, 0x00, 0x00, 0x00]
    elif ch == ord('('):
        bits = [0x00, 0x08, 0x10, 0x10, 0x10, 0x10, 0x08, 0x00]
    elif ch == ord(')'):
        bits = [0x00, 0x10, 0x08, 0x08, 0x08, 0x08, 0x10, 0x00]
    elif ch == ord('['):
        bits = [0x00, 0x3E, 0x20, 0x20, 0x20, 0x20, 0x3E, 0x00]
    elif ch == ord(']'):
        bits = [0x00, 0x7C, 0x04, 0x04, 0x04, 0x04, 0x7C, 0x00]
    elif ch == ord('{'):
        bits = [0x00, 0x0C, 0x10, 0x20, 0x10, 0x10, 0x0C, 0x00]
    elif ch == ord('}'):
        bits = [0x00, 0x60, 0x10, 0x08, 0x10, 0x10, 0x60, 0x00]
    elif ch == ord('<'):
        bits = [0x00, 0x04, 0x08, 0x10, 0x08, 0x04, 0x00, 0x00]
    elif ch == ord('>'):
        bits = [0x00, 0x20, 0x10, 0x08, 0x10, 0x20, 0x00, 0x00]
    elif ch == ord('_'):
        bits = [0x00] * 8
        bits[7] = 0x7E
    elif ch == ord(' '):
        bits = [0x00] * 8
    elif ch >= ord('a') and ch <= ord('z'):
        uc = ch - 32
        if uc == ord('A'):
            bits = [0x00, 0x00, 0x3C, 0x02, 0x3E, 0x42, 0x3E, 0x00]
        elif uc == ord('B'):
            bits = [0x00, 0x40, 0x40, 0x7C, 0x42, 0x42, 0x7C, 0x00]
        elif uc == ord('C'):
            bits = [0x00, 0x00, 0x3C, 0x42, 0x40, 0x42, 0x3C, 0x00]
        elif uc == ord('D'):
            bits = [0x00, 0x02, 0x02, 0x3E, 0x42, 0x42, 0x3E, 0x00]
        elif uc == ord('E'):
            bits = [0x00, 0x00, 0x3C, 0x42, 0x7E, 0x40, 0x3E, 0x00]
        elif uc == ord('F'):
            bits = [0x00, 0x0C, 0x12, 0x3E, 0x10, 0x10, 0x10, 0x00]
        elif uc == ord('G'):
            bits = [0x00, 0x00, 0x3E, 0x42, 0x42, 0x3E, 0x02, 0x3C]
        elif uc == ord('H'):
            bits = [0x00, 0x40, 0x40, 0x7C, 0x42, 0x42, 0x42, 0x00]
        elif uc == ord('I'):
            bits = [0x00, 0x18, 0x00, 0x38, 0x18, 0x18, 0x7E, 0x00]
        elif uc == ord('J'):
            bits = [0x00, 0x0C, 0x00, 0x0C, 0x0C, 0x0C, 0x4C, 0x38]
        elif uc == ord('K'):
            bits = [0x00, 0x40, 0x40, 0x44, 0x48, 0x70, 0x4C, 0x00]
        elif uc == ord('L'):
            bits = [0x00, 0x38, 0x08, 0x08, 0x08, 0x08, 0x3E, 0x00]
        elif uc == ord('M'):
            bits = [0x00, 0x00, 0x76, 0x5A, 0x4A, 0x42, 0x42, 0x00]
        elif uc == ord('N'):
            bits = [0x00, 0x00, 0x7C, 0x42, 0x42, 0x42, 0x42, 0x00]
        elif uc == ord('O'):
            bits = [0x00, 0x00, 0x3C, 0x42, 0x42, 0x42, 0x3C, 0x00]
        elif uc == ord('P'):
            bits = [0x00, 0x00, 0x7C, 0x42, 0x42, 0x7C, 0x40, 0x40]
        elif uc == ord('Q'):
            bits = [0x00, 0x00, 0x3E, 0x42, 0x42, 0x3E, 0x02, 0x02]
        elif uc == ord('R'):
            bits = [0x00, 0x00, 0x7C, 0x42, 0x40, 0x40, 0x40, 0x00]
        elif uc == ord('S'):
            bits = [0x00, 0x00, 0x3E, 0x40, 0x3C, 0x02, 0x7C, 0x00]
        elif uc == ord('T'):
            bits = [0x00, 0x10, 0x10, 0x7E, 0x10, 0x10, 0x0E, 0x00]
        elif uc == ord('U'):
            bits = [0x00, 0x00, 0x42, 0x42, 0x42, 0x42, 0x3E, 0x00]
        elif uc == ord('V'):
            bits = [0x00, 0x00, 0x42, 0x42, 0x42, 0x24, 0x18, 0x00]
        elif uc == ord('W'):
            bits = [0x00, 0x00, 0x42, 0x42, 0x4A, 0x5A, 0x26, 0x00]
        elif uc == ord('X'):
            bits = [0x00, 0x00, 0x42, 0x24, 0x18, 0x24, 0x42, 0x00]
        elif uc == ord('Y'):
            bits = [0x00, 0x00, 0x42, 0x42, 0x42, 0x3E, 0x02, 0x3C]
        elif uc == ord('Z'):
            bits = [0x00, 0x00, 0x7E, 0x04, 0x18, 0x20, 0x7E, 0x00]
        else:
            bits = [0x00, 0x7E, 0x81, 0xBD, 0x81, 0xBD, 0x81, 0x7E]
    else:
        bits = [0x00, 0x7E, 0x81, 0xBD, 0x81, 0xBD, 0x81, 0x7E]
    for row in range(8):
        byte_val = 0
        for col in range(8):
            if bits[row] & (0x80 >> col):
                byte_val |= (0x80 >> col)
        VGA_FONT[ch][row] = byte_val

for ch in range(32, 128):
    _font_for_ch(ch)


class VGA:
    MODE_TEXT = 0x03
    MODE_GFX = 0x13

    def __init__(self, bus=None):
        self.bus = bus
        self.mode = self.MODE_TEXT
        self.text_buffer = bytearray(VGA_TEXT_WIDTH * VGA_TEXT_HEIGHT * 2)
        self.gfx_buffer = bytearray(VGA_GFX_WIDTH * VGA_GFX_HEIGHT)
        self.palette = COLORS_16[:]
        self.cursor_x = 0
        self.cursor_y = 0
        self.cursor_visible = True
        self.overscan_color = 0
        self.port_3C0 = 0
        self.port_3C4 = 0
        self.port_3CE = 0
        self.dirty = True
        self.frame_count = 0

    def reset(self):
        self.mode = self.MODE_TEXT
        self.text_buffer = bytearray(VGA_TEXT_WIDTH * VGA_TEXT_HEIGHT * 2)
        self.gfx_buffer = bytearray(VGA_GFX_WIDTH * VGA_GFX_HEIGHT)
        self.cursor_x = 0
        self.cursor_y = 0
        self.dirty = True

    def tick(self):
        self.frame_count += 1

    def set_mode(self, mode):
        self.mode = mode
        self.dirty = True

    def read(self, addr, size=1):
        offset = addr - 0xA0000
        if self.mode == self.MODE_GFX:
            if offset < len(self.gfx_buffer):
                if size == 1:
                    return self.gfx_buffer[offset]
                elif size == 2:
                    return self.gfx_buffer[offset] | (self.gfx_buffer[offset + 1] << 8)
        else:
            if offset < len(self.text_buffer):
                if size == 1:
                    return self.text_buffer[offset]
                elif size == 2:
                    return self.text_buffer[offset] | (self.text_buffer[offset + 1] << 8)
        return 0

    def write(self, addr, value, size=1):
        offset = addr - 0xA0000
        if self.mode == self.MODE_GFX:
            if offset < len(self.gfx_buffer):
                if size == 1:
                    self.gfx_buffer[offset] = value & 0xFF
                elif size == 2:
                    self.gfx_buffer[offset] = value & 0xFF
                    self.gfx_buffer[offset + 1] = (value >> 8) & 0xFF
                self.dirty = True
        else:
            if offset < len(self.text_buffer):
                if size == 1:
                    self.text_buffer[offset] = value & 0xFF
                elif size == 2:
                    self.text_buffer[offset] = value & 0xFF
                    self.text_buffer[offset + 1] = (value >> 8) & 0xFF
                self.dirty = True

    def get_surface(self):
        if self.mode == self.MODE_GFX:
            return self._render_gfx()
        return self._render_text()

    def _render_text(self):
        import pygame
        surface = pygame.Surface((VGA_TEXT_WIDTH * 8, VGA_TEXT_HEIGHT * 16))
        for y in range(VGA_TEXT_HEIGHT):
            for x in range(VGA_TEXT_WIDTH):
                offset = (y * VGA_TEXT_WIDTH + x) * 2
                ch = self.text_buffer[offset]
                attr = self.text_buffer[offset + 1] if offset + 1 < len(self.text_buffer) else 0x07
                fg = attr & 0x0F
                bg = (attr >> 4) & 0x0F
                fg_color = self.palette[fg] if fg < len(self.palette) else (255, 255, 255)
                bg_color = self.palette[bg] if bg < len(self.palette) else (0, 0, 0)
                for row in range(16):
                    font_row = VGA_FONT[ch][row // 2] if ch < 256 else 0
                    for col in range(8):
                        if font_row & (0x80 >> col):
                            surface.set_at((x * 8 + col, y * 16 + row), fg_color)
                        else:
                            surface.set_at((x * 8 + col, y * 16 + row), bg_color)
        if self.cursor_visible:
            cx = self.cursor_x * 8
            cy = self.cursor_y * 16 + 12
            for dy in range(4):
                for dx in range(8):
                    surface.set_at((cx + dx, cy + dy), (255, 255, 255))
        return surface

    def _render_gfx(self):
        import pygame
        surface = pygame.Surface((VGA_GFX_WIDTH, VGA_GFX_HEIGHT))
        for y in range(VGA_GFX_HEIGHT):
            for x in range(VGA_GFX_WIDTH):
                idx = y * VGA_GFX_WIDTH + x
                if idx < len(self.gfx_buffer):
                    color_idx = self.gfx_buffer[idx]
                    if color_idx < len(self.palette):
                        surface.set_at((x, y), self.palette[color_idx])
                    else:
                        surface.set_at((x, y), (0, 0, 0))
        return surface

    def scroll(self, lines=1):
        row_size = VGA_TEXT_WIDTH * 2
        scroll_bytes = lines * row_size
        self.text_buffer = self.text_buffer[scroll_bytes:] + bytearray(scroll_bytes)
        self.dirty = True

    def put_char(self, ch, x=None, y=None, attr=0x07):
        if x is None:
            x = self.cursor_x
        if y is None:
            y = self.cursor_y
        if x >= VGA_TEXT_WIDTH:
            x = self.cursor_x
        if y >= VGA_TEXT_HEIGHT:
            y = self.cursor_y
        if 0 <= x < VGA_TEXT_WIDTH and 0 <= y < VGA_TEXT_HEIGHT:
            offset = (y * VGA_TEXT_WIDTH + x) * 2
            self.text_buffer[offset] = ch & 0xFF
            if offset + 1 < len(self.text_buffer):
                self.text_buffer[offset + 1] = attr
            self.dirty = True
