from .memory import Memory, MEM_SIZE, VIDEO_START, VIDEO_END
from ..devices.vga import VGA
from ..devices.keyboard import Keyboard
from ..devices.bios import BIOS
from ..devices.sound import SoundChip


class Bus:
    def __init__(self):
        self.memory = Memory()
        self.vga = VGA(self)
        self.keyboard = Keyboard()
        self.bios = BIOS(self)
        self.sound = SoundChip()
        self.devices = [self.vga, self.keyboard, self.bios, self.sound]
        self.cycle_count = 0

    def reset(self):
        self.cycle_count = 0
        for d in self.devices:
            d.reset()

    def tick(self):
        self.cycle_count += 1
        for d in self.devices:
            d.tick()

    def read(self, addr, size=1):
        if VIDEO_START <= addr < VIDEO_END:
            return self.vga.read(addr, size)
        return self.memory.read(addr, size)

    def write(self, addr, value, size=1):
        if VIDEO_START <= addr < VIDEO_END:
            self.vga.write(addr, value, size)
            self.memory.write(addr, value, size)
            return
        self.memory.write(addr, value, size)

    def read_seg(self, segment, offset, size=1):
        addr = ((segment << 4) + offset) & 0xFFFFF
        return self.read(addr, size)

    def write_seg(self, segment, offset, value, size=1):
        addr = ((segment << 4) + offset) & 0xFFFFF
        self.write(addr, value, size)

    def raise_interrupt(self, int_num):
        self.bios.handle_interrupt(int_num)

    def boot(self):
        self.reset()
        for i in range(256):
            self.memory.data[i * 4] = 0xCF
        msg = "PyVM BIOS v1.0\x0d\x0a\x0d\x0aSystem initialized.\x0d\x0aNo bootable device found.\x0d\x0a\x0d\x0aPress F1=reset  F2=pause  F3=step"
        x = y = 0
        for ch in msg:
            if ch in '\r\n':
                y += 1
                x = 0
            else:
                self.vga.put_char(ord(ch), x, y, 0x07)
                x += 1
        self.vga.cursor_x = 0
        self.vga.cursor_y = y + 1
        self.memory.data[0xFFFF0] = 0xF4

    def get_vga_surface(self):
        return self.vga.get_surface()
