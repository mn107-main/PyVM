class BIOS:
    def __init__(self, bus):
        self.bus = bus
        self._ports = {}
        self.ticks = 0
        self.equipment = 0x01
        self.screen_columns = 80
        self.screen_rows = 25
        self.active_page = 0
        self.video_mode = 0x03
        self.cpu = None

    def reset(self):
        self.ticks = 0

    def tick(self):
        self.ticks += 1

    def handle_interrupt(self, int_num):
        handlers = {
            0x10: self.int_10,
            0x13: self.int_13,
            0x15: self.int_15,
            0x16: self.int_16,
            0x19: self.int_19,
            0x1A: self.int_1A,
            0x20: self.int_20,
            0x21: self.int_21,
        }
        handler = handlers.get(int_num)
        if handler:
            handler()

    def inb(self, port):
        port = port & 0xFFFF
        if port in self._ports:
            return self._ports[port]
        return 0xFF

    def inw(self, port):
        return self.inb(port) | (self.inb(port + 1) << 8)

    def outb(self, port, value):
        self._ports[port & 0xFFFF] = value & 0xFF

    def outw(self, port, value):
        self.outb(port, value & 0xFF)
        self.outb(port + 1, (value >> 8) & 0xFF)

    def install(self, cpu):
        self.cpu = cpu

    def int_10(self):
        cpu = self.cpu
        vga = self.bus.vga
        ah = cpu.get_reg8('AH')
        if ah == 0x00:
            vga.set_mode(cpu.get_reg8('AL') & 0x7F)
            self.video_mode = cpu.get_reg8('AL')
        elif ah == 0x02:
            cpu.get_reg8('BH')
            vga.cursor_y = cpu.get_reg8('DH')
            vga.cursor_x = cpu.get_reg8('DL')
        elif ah == 0x03:
            cpu.get_reg8('BH')
            cpu.set_reg8('DH', vga.cursor_y)
            cpu.set_reg8('DL', vga.cursor_x)
        elif ah == 0x06:
            al = cpu.get_reg8('AL')
            if al == 0:
                al = 25
            vga.scroll(al)
        elif ah == 0x09:
            if vga.mode == vga.MODE_GFX:
                return
            al = cpu.get_reg8('AL')
            bl = cpu.get_reg8('BL')
            bh = cpu.get_reg8('BH')
            cx = cpu.get_reg16('CX')
            for _ in range(cx):
                vga.put_char(al, vga.cursor_x, vga.cursor_y, bl)
                vga.cursor_x += 1
                if vga.cursor_x >= 80:
                    vga.cursor_x = 0
                    vga.cursor_y += 1
        elif ah == 0x0A:
            if vga.mode == vga.MODE_GFX:
                return
            al = cpu.get_reg8('AL')
            cx = cpu.get_reg16('CX')
            for _ in range(cx):
                vga.put_char(al, vga.cursor_x, vga.cursor_y)
                vga.cursor_x += 1
                if vga.cursor_x >= 80:
                    vga.cursor_x = 0
                    vga.cursor_y += 1
        elif ah == 0x0E:
            al = cpu.get_reg8('AL')
            if al == 0x08:
                if vga.cursor_x > 0:
                    vga.cursor_x -= 1
                vga.put_char(0x20, vga.cursor_x, vga.cursor_y)
            elif al == 0x0D:
                vga.cursor_x = 0
            elif al == 0x0A:
                vga.cursor_y += 1
                if vga.cursor_y >= 25:
                    vga.scroll(1)
                    vga.cursor_y = 24
            else:
                vga.put_char(al, vga.cursor_x, vga.cursor_y)
                vga.cursor_x += 1
                if vga.cursor_x >= 80:
                    vga.cursor_x = 0
                    vga.cursor_y += 1
                    if vga.cursor_y >= 25:
                        vga.scroll(1)
                        vga.cursor_y = 24

    def int_13(self):
        cpu = self.cpu
        ah = cpu.get_reg8('AH')
        if ah in (0x00,):
            cpu.set_reg8('AH', 0)
            cpu.flags.set(0x0001, False)
        elif ah in (0x02, 0x03):
            cpu.set_reg8('AH', 0)
            cpu.flags.set(0x0001, False)

    def int_15(self):
        cpu = self.cpu
        ah = cpu.get_reg8('AH')
        if ah == 0x88:
            cpu.set_reg16('AX', 0x200)
        elif ah == 0xC0:
            cpu.set_reg8('BH', 0)
            cpu.set_reg8('BL', self.equipment)
        else:
            cpu.set_reg8('AH', 0x86)

    def int_16(self):
        cpu = self.cpu
        kbd = self.bus.keyboard
        ah = cpu.get_reg8('AH')
        if ah == 0x00:
            ch = kbd.get_char()
            while ch == 0:
                ch = kbd.get_char()
            cpu.set_reg8('AL', ch)
            cpu.set_reg8('AH', 0)
        elif ah == 0x01:
            if kbd.buffer_size() > 0:
                cpu.set_reg8('AL', kbd.buffer[kbd.head])
                cpu.set_reg8('AH', 0)
            else:
                cpu.set_reg8('AL', 0)
                cpu.set_reg8('AH', 1)
        elif ah == 0x02:
            s = 0
            if kbd.shift_pressed: s |= 3
            if kbd.ctrl_pressed: s |= 4
            if kbd.alt_pressed: s |= 8
            if kbd.caps_lock: s |= 0x40
            if kbd.num_lock: s |= 0x20
            if kbd.scroll_lock: s |= 0x10
            cpu.set_reg8('AL', s)

    def int_19(self):
        if self.cpu:
            self.cpu.reset()
            self.cpu.set_seg('CS', 0xF000)
            self.cpu.set_seg('DS', 0x0040)
            self.cpu.set_seg('ES', 0x0000)
            self.cpu.set_seg('SS', 0x0000)
            self.cpu._reg16['SP'] = 0x7C00
            self.cpu.ip = 0xFFF0
            self.cpu.halted = False

    def int_1A(self):
        cpu = self.cpu
        ah = cpu.get_reg8('AH')
        if ah == 0x00:
            cpu.set_reg16('CX', (self.ticks >> 16) & 0xFFFF)
            cpu.set_reg16('DX', self.ticks & 0xFFFF)
            cpu.set_reg8('AL', 0)
        elif ah == 0x01:
            self.ticks = (cpu.get_reg16('CX') << 16) | cpu.get_reg16('DX')

    def int_20(self):
        if self.cpu:
            self.cpu.halted = True

    def int_21(self):
        cpu = self.cpu
        ah = cpu.get_reg8('AH')
        if ah == 0x09:
            ds = cpu.get_seg('DS')
            dx = cpu.get_reg16('DX')
            addr = (ds << 4) + dx
            msg = []
            while True:
                ch = self.bus.read(addr, 1)
                addr += 1
                if ch == ord('$'):
                    break
                msg.append(ch)
            for ch in bytes(msg):
                self.bus.vga.put_char(ch)
                self.bus.vga.cursor_x += 1
                if self.bus.vga.cursor_x >= 80:
                    self.bus.vga.cursor_x = 0
                    self.bus.vga.cursor_y += 1
        elif ah == 0x02:
            dl = cpu.get_reg8('DL')
            self.bus.vga.put_char(dl)
            self.bus.vga.cursor_x += 1
            if self.bus.vga.cursor_x >= 80:
                self.bus.vga.cursor_x = 0
                self.bus.vga.cursor_y += 1
        elif ah == 0x4C:
            cpu.halted = True
