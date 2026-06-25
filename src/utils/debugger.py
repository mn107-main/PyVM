class Debugger:
    def __init__(self, cpu, bus):
        self.cpu = cpu
        self.bus = bus
        self.breakpoints = set()
        self.watchpoints = {}
        self.tracing = False
        self.history = []
        self.max_history = 1000

    def set_breakpoint(self, addr):
        self.breakpoints.add(addr)

    def clear_breakpoint(self, addr):
        self.breakpoints.discard(addr)

    def add_watch(self, addr, name=''):
        self.watchpoints[addr] = name

    def clear_watch(self, addr):
        self.watchpoints.pop(addr, None)

    def step_into(self):
        old_ip = self.cpu.ip
        self.cpu.step()
        self.history.append((old_ip, self._capture_state()))
        if len(self.history) > self.max_history:
            self.history.pop(0)

    def step_over(self):
        ip_before = self.cpu.ip
        byte = self.cpu.read_mem(self.cpu._seg['CS'], ip_before, 1)
        if byte == 0xE8:
            call_ret = (ip_before + 3) & 0xFFFF
            while self.cpu.ip != call_ret and not self.cpu.halted:
                self.cpu.step()
        else:
            self.cpu.step()

    def _capture_state(self):
        return {
            'regs': {r: self.cpu._reg16[r] for r in ['AX', 'BX', 'CX', 'DX', 'SP', 'BP', 'SI', 'DI']},
            'segs': {s: self.cpu._seg[s] for s in ['CS', 'DS', 'ES', 'SS']},
            'ip': self.cpu.ip,
            'flags': self.cpu.flags.to_dict(),
        }

    def disassemble(self, addr, count=1):
        result = []
        ip = addr
        for _ in range(count):
            byte = self.cpu.read_mem(self.cpu._seg['CS'], ip, 1)
            mnemonic = 'DB'
            from ..core.opcodes import OPCODES
            if byte in OPCODES:
                mnemonic = OPCODES[byte][0]
                size = self._instr_size(mnemonic)
            else:
                size = 1
            bytes_str = ' '.join(f'{self.cpu.read_mem(self.cpu._seg["CS"], (ip + j) & 0xFFFF, 1):02X}' for j in range(size))
            result.append(f'{ip:04X}: {bytes_str:12s} {mnemonic}')
            ip = (ip + size) & 0xFFFF
        return '\n'.join(result)

    def _instr_size(self, mnemonic):
        one_byte = {'NOP', 'HLT', 'CLC', 'STC', 'CLI', 'STI', 'CLD', 'STD', 'CMC', 'RET', 'IRET', 'INT3'}
        two_byte = {'PUSH', 'POP', 'INC', 'DEC', 'INT', 'JMP', 'JZ', 'JNZ', 'JC', 'JNC',
                    'JO', 'JNO', 'JS', 'JNS', 'JBE', 'JA', 'JL', 'JGE', 'JLE', 'JG',
                    'JP', 'JNP', 'LOOP', 'LOOPE', 'LOOPNE', 'JCXZ'}
        if mnemonic in one_byte:
            return 1
        if mnemonic in two_byte:
            return 2
        return 3

    def dump_memory(self, seg, offset, length=16):
        lines = []
        for i in range(0, length, 16):
            addr = ((seg << 4) + offset + i) & 0xFFFFF
            hex_bytes = ' '.join(f'{self.bus.read(addr + j, 1):02X}' for j in range(min(16, length - i)))
            ascii_bytes = ''.join(chr(self.bus.read(addr + j, 1)) if 32 <= self.bus.read(addr + j, 1) <= 126 else '.' for j in range(min(16, length - i)))
            lines.append(f'{addr:05X}: {hex_bytes:48s} {ascii_bytes}')
        return '\n'.join(lines)

    def get_stack_trace(self, count=8):
        lines = []
        sp = self.cpu._reg16['SP']
        ss = self.cpu._seg['SS']
        for i in range(count):
            addr = ((ss << 4) + sp + i * 2) & 0xFFFFF
            val = self.bus.read(addr, 2)
            lines.append(f'{sp + i * 2:04X}: {val:04X}')
        return '\n'.join(lines)

    def print_state(self):
        cpu = self.cpu
        regs = '  '.join(f'{r}={cpu._reg16[r]:04X}' for r in ['AX', 'BX', 'CX', 'DX'])
        spi = f'SP={cpu._reg16["SP"]:04X}  BP={cpu._reg16["BP"]:04X}  IP={cpu.ip:04X}'
        segs = '  '.join(f'{s}={cpu._seg[s]:04X}' for s in ['CS', 'DS', 'ES', 'SS'])
        flags = ' '.join(k for k, v in cpu.flags.to_dict().items() if v)
        return f'{regs}\n{spi}\n{segs}\nFLAGS: {flags}'
