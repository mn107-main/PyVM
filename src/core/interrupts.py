class InterruptController:
    def __init__(self, bus):
        self.bus = bus
        self.enabled = True
        self.pending = []

    def request(self, int_num):
        self.pending.append(int_num)

    def acknowledge(self):
        if self.pending:
            return self.pending.pop(0)
        return None

    def handle(self, cpu, int_num):
        ivt_entry = int_num * 4
        ip_low = self.bus.read(ivt_entry, 2)
        ip_high = self.bus.read(ivt_entry + 2, 2)
        handler = (ip_high << 4) + ip_low
        if handler == 0:
            raise RuntimeError(f"Unhandled interrupt {int_num:#04x}")
        flags_word = cpu.flags.value
        cpu.push(flags_word)
        cpu.push(cpu.get_seg('CS'))
        cpu.push(cpu.ip)
        cpu.set_seg('CS', (handler >> 16) & 0xFFFF)
        cpu.ip = handler & 0xFFFF
