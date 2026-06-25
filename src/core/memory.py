MEM_SIZE = 0x110000  # 1088KB
CONVENTIONAL_END = 0xA0000
VIDEO_START = 0xA0000
VIDEO_END = 0xC0000
ROM_START = 0xC0000
ROM_END = 0xF0000
BIOS_START = 0xF0000
BIOS_END = 0x100000


class Memory:
    def __init__(self):
        self.data = bytearray(MEM_SIZE)
        self.bios_rom = bytearray(0x10000)
        self.rom = bytearray(0x30000)

    def read(self, addr, size=1):
        if addr < 0 or addr + size > MEM_SIZE:
            raise ValueError(f"Memory read out of bounds: {addr:#x}, size={size}")
        if size == 1:
            return self.data[addr]
        elif size == 2:
            return self.data[addr] | (self.data[addr + 1] << 8)
        elif size == 4:
            return (self.data[addr] | (self.data[addr + 1] << 8) |
                    (self.data[addr + 2] << 16) | (self.data[addr + 3] << 24))
        else:
            return int.from_bytes(self.data[addr:addr + size], 'little')

    def write(self, addr, value, size=1):
        if addr < 0 or addr + size > MEM_SIZE:
            raise ValueError(f"Memory write out of bounds: {addr:#x}, size={size}")
        if addr >= BIOS_START:
            return
        if size == 1:
            self.data[addr] = value & 0xFF
        elif size == 2:
            self.data[addr] = value & 0xFF
            self.data[addr + 1] = (value >> 8) & 0xFF
        elif size == 4:
            self.data[addr] = value & 0xFF
            self.data[addr + 1] = (value >> 8) & 0xFF
            self.data[addr + 2] = (value >> 16) & 0xFF
            self.data[addr + 3] = (value >> 24) & 0xFF
        else:
            for i in range(size):
                self.data[addr + i] = (value >> (i * 8)) & 0xFF

    def read_seg(self, segment, offset, size=1):
        addr = ((segment << 4) + offset) & 0xFFFFF
        return self.read(addr, size)

    def write_seg(self, segment, offset, value, size=1):
        addr = ((segment << 4) + offset) & 0xFFFFF
        self.write(addr, value, size)

    def load_bios(self, data):
        size = min(len(data), len(self.bios_rom))
        self.bios_rom[:size] = data[:size]
        self.data[BIOS_START:BIOS_START + size] = self.bios_rom[:size]

    def load_rom(self, data, offset=0):
        size = min(len(data), len(self.rom) - offset)
        self.rom[offset:offset + size] = data[:size]
        addr = ROM_START + offset
        self.data[addr:addr + size] = self.rom[offset:offset + size]

    def load(self, data, addr=0):
        size = min(len(data), MEM_SIZE - addr)
        self.data[addr:addr + size] = data[:size]

    def get_ivt(self):
        ivt = {}
        for i in range(256):
            ptr = self.read(i * 4, 4)
            if ptr:
                ivt[i] = ptr
        return ivt

    def set_ivt(self, int_num, handler_addr):
        self.write(int_num * 4, handler_addr & 0xFFFF, 2)
        self.write(int_num * 4 + 2, (handler_addr >> 16) & 0xFFFF, 2)

    def fill(self, addr, value, size):
        for i in range(size):
            self.data[addr + i] = value & 0xFF

    def snapshot(self):
        return bytes(self.data)

    def restore(self, data):
        self.data = bytearray(data)
