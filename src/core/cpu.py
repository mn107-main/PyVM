from .opcodes import OPCODES, decode_modrm, REG8_NAMES, REG16_NAMES

FLAG_CF = 1 << 0
FLAG_PF = 1 << 2
FLAG_AF = 1 << 4
FLAG_ZF = 1 << 6
FLAG_SF = 1 << 7
FLAG_IF = 1 << 9
FLAG_DF = 1 << 10
FLAG_OF = 1 << 11


class CPU:
    def __init__(self, bus):
        self.bus = bus
        self._reg16 = {'AX': 0, 'BX': 0, 'CX': 0, 'DX': 0,
                       'SP': 0x7C00, 'BP': 0, 'SI': 0, 'DI': 0}
        self._seg = {'CS': 0xF000, 'DS': 0, 'ES': 0, 'SS': 0}
        self.ip = 0xFFF0
        self.flags = Flags()
        self.halted = False
        self.instruction_count = 0
        self._prefix = None
        self._custom_instructions = {}
        self._reg8_map = {
            'AL': ('AX', 0), 'AH': ('AX', 8),
            'BL': ('BX', 0), 'BH': ('BX', 8),
            'CL': ('CX', 0), 'CH': ('CX', 8),
            'DL': ('DX', 0), 'DH': ('DX', 8),
        }

    def reset(self):
        self._reg16.update({'AX': 0, 'BX': 0, 'CX': 0, 'DX': 0,
                            'SP': 0x7C00, 'BP': 0, 'SI': 0, 'DI': 0})
        self._seg.update({'CS': 0xF000, 'DS': 0, 'ES': 0, 'SS': 0})
        self.ip = 0xFFF0
        self.flags.value = 0x0002
        self.halted = False
        self.instruction_count = 0

    def get_reg16(self, name):
        return self._reg16[name.upper()]

    def set_reg16(self, name, value):
        self._reg16[name.upper()] = value & 0xFFFF

    def get_reg8(self, name):
        name = name.upper()
        reg16_name, shift = self._reg8_map[name]
        return (self._reg16[reg16_name] >> shift) & 0xFF

    def set_reg8(self, name, value):
        name = name.upper()
        reg16_name, shift = self._reg8_map[name]
        mask = 0xFF << shift
        self._reg16[reg16_name] = (self._reg16[reg16_name] & ~mask) | ((value & 0xFF) << shift)

    def get_seg(self, name):
        return self._seg[name.upper()]

    def set_seg(self, name, value):
        self._seg[name.upper()] = value & 0xFFFF

    def read_byte(self, addr):
        return self.bus.read(addr, 1)

    def read_word(self, addr):
        return self.bus.read(addr, 2)

    def write_byte(self, addr, value):
        self.bus.write(addr, value & 0xFF, 1)

    def write_word(self, addr, value):
        self.bus.write(addr, value & 0xFFFF, 2)

    def read_mem(self, seg, offset, size=1):
        return self.bus.read_seg(seg, offset, size)

    def write_mem(self, seg, offset, value, size=1):
        self.bus.write_seg(seg, offset, value, size)

    def push(self, value):
        self._reg16['SP'] = (self._reg16['SP'] - 2) & 0xFFFF
        self.write_mem(self._seg['SS'], self._reg16['SP'], value & 0xFFFF, 2)

    def pop(self):
        value = self.read_mem(self._seg['SS'], self._reg16['SP'], 2)
        self._reg16['SP'] = (self._reg16['SP'] + 2) & 0xFFFF
        return value

    def fetch(self):
        value = self.read_mem(self._seg['CS'], self.ip, 1)
        self.ip = (self.ip + 1) & 0xFFFF
        return value

    def fetch_word(self):
        value = self.read_mem(self._seg['CS'], self.ip, 2)
        self.ip = (self.ip + 2) & 0xFFFF
        return value

    def fetch_short(self):
        value = self.fetch()
        if value >= 128:
            value -= 256
        return value

    def get_ea(self, mod, rm, size=1):
        if mod == 3:
            return ('reg', rm, size)
        if mod == 0:
            if rm == 6:
                offset = self.fetch_word()
            else:
                offset = self._get_rm_value(rm)
        elif mod == 1:
            offset = (self._get_rm_value(rm) + self.fetch_short()) & 0xFFFF
        else:
            offset = (self._get_rm_value(rm) + self.fetch_word()) & 0xFFFF
        seg = self._seg['DS']
        return ('mem', ((seg << 4) + offset) & 0xFFFFF, size)

    def _get_rm_value(self, rm):
        mapping = {0: 'BX', 1: 'SI', 2: 'DI', 3: 'BP', 4: 'BX', 5: 'SI', 6: 'DI', 7: 'BX'}
        base = mapping[rm % 8]
        if rm in (0, 4):
            return self._reg16['BX'] + (self._reg16['SI'] if rm == 0 else self._reg16['DI'])
        elif rm in (1, 5):
            return self._reg16['BX'] + (self._reg16['DI'] if rm == 1 else self._reg16['SI'])
        elif rm == 2:
            return self._reg16['BP'] + self._reg16['SI']
        elif rm == 3:
            return self._reg16['BP'] + self._reg16['DI']
        elif rm == 6:
            return self._reg16['BP'] if base == 'BP' else 0
        elif rm == 7:
            return self._reg16['BX']
        return 0

    def read_ea(self, mod, rm, size=1):
        ea = self.get_ea(mod, rm, size)
        if ea[0] == 'reg':
            val = self._read_reg_by_index(ea[1], size)
        else:
            val = self.bus.read(ea[1], size)
        return val

    def write_ea(self, mod, rm, value, size=1):
        ea = self.get_ea(mod, rm, size)
        if ea[0] == 'reg':
            self._write_reg_by_index(ea[1], value, size)
        else:
            self.bus.write(ea[1], value, size)

    def _read_reg_by_index(self, idx, size=2):
        if size == 1:
            return self.get_reg8(REG8_NAMES[idx])
        else:
            return self._reg16[REG16_NAMES[idx]]

    def _write_reg_by_index(self, idx, value, size=2):
        if size == 1:
            self.set_reg8(REG8_NAMES[idx], value)
        else:
            self._reg16[REG16_NAMES[idx]] = value & 0xFFFF

    def step(self):
        if self.halted:
            return
        self.instruction_count += 1
        byte = self.fetch()
        if byte in OPCODES:
            op_info = OPCODES[byte]
            name = op_info[0]
            handler = getattr(self, f'op_{name.lower()}', None)
            if handler:
                handler(byte, op_info)
            else:
                raise NotImplementedError(f"Opcode {name} ({byte:#04x}) not implemented")
        else:
            if byte == 0x0F:
                second = self.fetch()
                raise NotImplementedError(f"Two-byte opcode 0F {second:#04x} not implemented")
            else:
                raise NotImplementedError(f"Unknown opcode {byte:#04x}")

    def set_flags_add(self, a, b, result, size=16):
        mask = 0xFF if size == 8 else 0xFFFF
        sign_mask = 0x80 if size == 8 else 0x8000
        self.flags.set(FLAG_CF, result > mask)
        self.flags.set(FLAG_ZF, (result & mask) == 0)
        self.flags.set(FLAG_SF, bool(result & sign_mask))
        self.flags.set(FLAG_OF, ((a & sign_mask) == (b & sign_mask)) and
                       ((result & sign_mask) != (a & sign_mask)))

    def set_flags_sub(self, a, b, result, size=16):
        mask = 0xFF if size == 8 else 0xFFFF
        sign_mask = 0x80 if size == 8 else 0x8000
        self.flags.set(FLAG_CF, a < b)
        self.flags.set(FLAG_ZF, (result & mask) == 0)
        self.flags.set(FLAG_SF, bool(result & sign_mask))
        self.flags.set(FLAG_OF, ((a & sign_mask) != (b & sign_mask)) and
                       ((result & sign_mask) != (a & sign_mask)))

    def set_flags_logic(self, result, size=16):
        mask = 0xFF if size == 8 else 0xFFFF
        sign_mask = 0x80 if size == 8 else 0x8000
        self.flags.set(FLAG_CF, False)
        self.flags.set(FLAG_OF, False)
        self.flags.set(FLAG_ZF, (result & mask) == 0)
        self.flags.set(FLAG_SF, bool(result & sign_mask))

    def op_mov(self, byte, info):
        if byte in range(0xB0, 0xB8):
            reg = REG8_NAMES[byte - 0xB0]
            self.set_reg8(reg, self.fetch())
        elif byte in range(0xB8, 0xC0):
            reg = REG16_NAMES[byte - 0xB8]
            self._reg16[reg] = self.fetch_word()
        elif byte == 0xA0:
            addr = self.fetch_word()
            self.set_reg8('AL', self.read_mem(self._seg['DS'], addr, 1))
        elif byte == 0xA1:
            addr = self.fetch_word()
            self._reg16['AX'] = self.read_mem(self._seg['DS'], addr, 2)
        elif byte == 0xA2:
            addr = self.fetch_word()
            self.write_mem(self._seg['DS'], addr, self.get_reg8('AL'), 1)
        elif byte == 0xA3:
            addr = self.fetch_word()
            self.write_mem(self._seg['DS'], addr, self._reg16['AX'], 2)
        elif byte in (0x88, 0x8A):
            modrm = self.fetch()
            mod, reg, rm = decode_modrm(modrm)
            if byte == 0x8A:
                src = self.read_ea(mod, rm, 1)
                self.write_ea(mod, reg, src, 1)
            else:
                src = self.read_ea(mod, reg, 1)
                self.write_ea(mod, rm, src, 1)
        elif byte in (0x89, 0x8B):
            modrm = self.fetch()
            mod, reg, rm = decode_modrm(modrm)
            if byte == 0x8B:
                src = self.read_ea(mod, rm, 2)
                self.write_ea(mod, reg, src, 2)
            else:
                src = self.read_ea(mod, reg, 2)
                self.write_ea(mod, rm, src, 2)
        elif byte == 0xC6:
            modrm = self.fetch()
            mod, reg, rm = decode_modrm(modrm)
            self.write_ea(mod, rm, self.fetch(), 1)
        elif byte == 0xC7:
            modrm = self.fetch()
            mod, reg, rm = decode_modrm(modrm)
            self.write_ea(mod, rm, self.fetch_word(), 2)
        else:
            raise NotImplementedError(f"MOV opcode {byte:#04x}")

    def op_add(self, byte, info):
        if byte in (0x04, 0x05):
            size = 1 if byte == 0x04 else 2
            val = self.fetch() if size == 1 else self.fetch_word()
            reg_val = self.get_reg8('AL') if size == 1 else self._reg16['AX']
            result = reg_val + val
            self.set_flags_add(reg_val, val, result, size * 8)
            if size == 1:
                self.set_reg8('AL', result)
            else:
                self._reg16['AX'] = result
        elif byte in (0x00, 0x01):
            modrm = self.fetch()
            mod, reg, rm = decode_modrm(modrm)
            size = 1 if byte == 0x00 else 2
            src = self.read_ea(mod, reg, size)
            dst = self.read_ea(mod, rm, size)
            result = dst + src
            self.set_flags_add(dst, src, result, size * 8)
            self.write_ea(mod, rm, result, size)
        else:
            raise NotImplementedError(f"ADD opcode {byte:#04x}")

    def op_sub(self, byte, info):
        if byte in (0x2C, 0x2D):
            size = 1 if byte == 0x2C else 2
            val = self.fetch() if size == 1 else self.fetch_word()
            reg_val = self.get_reg8('AL') if size == 1 else self._reg16['AX']
            result = reg_val - val
            self.set_flags_sub(reg_val, val, result, size * 8)
            if size == 1:
                self.set_reg8('AL', result)
            else:
                self._reg16['AX'] = result
        elif byte in (0x28, 0x29):
            modrm = self.fetch()
            mod, reg, rm = decode_modrm(modrm)
            size = 1 if byte == 0x28 else 2
            src = self.read_ea(mod, reg, size)
            dst = self.read_ea(mod, rm, size)
            result = dst - src
            self.set_flags_sub(dst, src, result, size * 8)
            self.write_ea(mod, rm, result, size)
        else:
            raise NotImplementedError(f"SUB opcode {byte:#04x}")

    def op_cmp(self, byte, info):
        if byte in (0x3C, 0x3D):
            size = 1 if byte == 0x3C else 2
            val = self.fetch() if size == 1 else self.fetch_word()
            reg_val = self.get_reg8('AL') if size == 1 else self._reg16['AX']
            result = reg_val - val
            self.set_flags_sub(reg_val, val, result, size * 8)
        elif byte in (0x38, 0x39):
            modrm = self.fetch()
            mod, reg, rm = decode_modrm(modrm)
            size = 1 if byte == 0x38 else 2
            src = self.read_ea(mod, reg, size)
            dst = self.read_ea(mod, rm, size)
            result = dst - src
            self.set_flags_sub(dst, src, result, size * 8)
        else:
            raise NotImplementedError(f"CMP opcode {byte:#04x}")

    def op_and(self, byte, info):
        if byte in (0x24, 0x25):
            size = 1 if byte == 0x24 else 2
            val = self.fetch() if size == 1 else self.fetch_word()
            reg_val = self.get_reg8('AL') if size == 1 else self._reg16['AX']
            result = reg_val & val
            self.set_flags_logic(result, size * 8)
            if size == 1:
                self.set_reg8('AL', result)
            else:
                self._reg16['AX'] = result
        elif byte in (0x20, 0x21):
            modrm = self.fetch()
            mod, reg, rm = decode_modrm(modrm)
            size = 1 if byte == 0x20 else 2
            src = self.read_ea(mod, reg, size)
            dst = self.read_ea(mod, rm, size)
            result = dst & src
            self.set_flags_logic(result, size * 8)
            self.write_ea(mod, rm, result, size)
        else:
            raise NotImplementedError(f"AND opcode {byte:#04x}")

    def op_or(self, byte, info):
        if byte in (0x0C, 0x0D):
            size = 1 if byte == 0x0C else 2
            val = self.fetch() if size == 1 else self.fetch_word()
            reg_val = self.get_reg8('AL') if size == 1 else self._reg16['AX']
            result = reg_val | val
            self.set_flags_logic(result, size * 8)
            if size == 1:
                self.set_reg8('AL', result)
            else:
                self._reg16['AX'] = result
        elif byte in (0x08, 0x09):
            modrm = self.fetch()
            mod, reg, rm = decode_modrm(modrm)
            size = 1 if byte == 0x08 else 2
            src = self.read_ea(mod, reg, size)
            dst = self.read_ea(mod, rm, size)
            result = dst | src
            self.set_flags_logic(result, size * 8)
            self.write_ea(mod, rm, result, size)
        else:
            raise NotImplementedError(f"OR opcode {byte:#04x}")

    def op_xor(self, byte, info):
        if byte in (0x34, 0x35):
            size = 1 if byte == 0x34 else 2
            val = self.fetch() if size == 1 else self.fetch_word()
            reg_val = self.get_reg8('AL') if size == 1 else self._reg16['AX']
            result = reg_val ^ val
            self.set_flags_logic(result, size * 8)
            if size == 1:
                self.set_reg8('AL', result)
            else:
                self._reg16['AX'] = result
        elif byte in (0x30, 0x31):
            modrm = self.fetch()
            mod, reg, rm = decode_modrm(modrm)
            size = 1 if byte == 0x30 else 2
            src = self.read_ea(mod, reg, size)
            dst = self.read_ea(mod, rm, size)
            result = dst ^ src
            self.set_flags_logic(result, size * 8)
            self.write_ea(mod, rm, result, size)
        else:
            raise NotImplementedError(f"XOR opcode {byte:#04x}")

    def op_inc(self, byte, info):
        reg = info[1]
        self._reg16[reg] = (self._reg16[reg] + 1) & 0xFFFF

    def op_dec(self, byte, info):
        reg = info[1]
        self._reg16[reg] = (self._reg16[reg] - 1) & 0xFFFF

    def op_push(self, byte, info):
        sp_before = self._reg16['SP']
        if info[1] == 'SP':
            self.push(sp_before)
        else:
            self.push(self._reg16[info[1]])

    def op_pop(self, byte, info):
        self._reg16[info[1]] = self.pop()

    def op_jmp(self, byte, info):
        if byte == 0xEB:
            disp = self.fetch_short()
            self.ip = (self.ip + disp) & 0xFFFF
        elif byte == 0xE9:
            disp = self.fetch_word()
            self.ip = (self.ip + disp) & 0xFFFF
        elif byte == 0xEA:
            ip = self.fetch_word()
            cs = self.fetch_word()
            self._seg['CS'] = cs
            self.ip = ip

    def op_call(self, byte, info):
        offset = self.fetch_word()
        self.push(self.ip)
        self.ip = (self.ip + offset) & 0xFFFF

    def op_ret(self, byte, info):
        if byte == 0xC2:
            self.fetch_word()
        self.ip = self.pop()

    def op_retf(self, byte, info):
        if byte == 0xCA:
            self.fetch_word()
        self.ip = self.pop()
        self._seg['CS'] = self.pop()

    def op_int(self, byte, info):
        int_num = self.fetch()
        self.bus.raise_interrupt(int_num)

    def op_int3(self, byte, info):
        self.bus.raise_interrupt(3)

    def op_iret(self, byte, info):
        self.ip = self.pop()
        self._seg['CS'] = self.pop()
        self.flags.value = self.pop() | 0x0002

    def op_nop(self, byte, info):
        pass

    def op_hlt(self, byte, info):
        self.halted = True

    def op_clc(self, byte, info):
        self.flags.set(FLAG_CF, False)

    def op_stc(self, byte, info):
        self.flags.set(FLAG_CF, True)

    def op_cli(self, byte, info):
        self.flags.set(FLAG_IF, False)

    def op_sti(self, byte, info):
        self.flags.set(FLAG_IF, True)

    def op_cld(self, byte, info):
        self.flags.set(FLAG_DF, False)

    def op_std(self, byte, info):
        self.flags.set(FLAG_DF, True)

    def op_cmc(self, byte, info):
        self.flags.set(FLAG_CF, not self.flags.get(FLAG_CF))

    def _jump_short(self, cond):
        disp = self.fetch_short()
        if cond:
            self.ip = (self.ip + disp) & 0xFFFF

    def op_jz(self, byte, info):
        self._jump_short(self.flags.get(FLAG_ZF))

    def op_jnz(self, byte, info):
        self._jump_short(not self.flags.get(FLAG_ZF))

    def op_jc(self, byte, info):
        self._jump_short(self.flags.get(FLAG_CF))

    def op_jnc(self, byte, info):
        self._jump_short(not self.flags.get(FLAG_CF))

    def op_jo(self, byte, info):
        self._jump_short(self.flags.get(FLAG_OF))

    def op_jno(self, byte, info):
        self._jump_short(not self.flags.get(FLAG_OF))

    def op_js(self, byte, info):
        self._jump_short(self.flags.get(FLAG_SF))

    def op_jns(self, byte, info):
        self._jump_short(not self.flags.get(FLAG_SF))

    def op_jbe(self, byte, info):
        self._jump_short(self.flags.get(FLAG_CF) or self.flags.get(FLAG_ZF))

    def op_ja(self, byte, info):
        self._jump_short(not self.flags.get(FLAG_CF) and not self.flags.get(FLAG_ZF))

    def op_jl(self, byte, info):
        self._jump_short(self.flags.get(FLAG_SF) != self.flags.get(FLAG_OF))

    def op_jge(self, byte, info):
        self._jump_short(self.flags.get(FLAG_SF) == self.flags.get(FLAG_OF))

    def op_jle(self, byte, info):
        self._jump_short(self.flags.get(FLAG_ZF) or (self.flags.get(FLAG_SF) != self.flags.get(FLAG_OF)))

    def op_jg(self, byte, info):
        self._jump_short(not self.flags.get(FLAG_ZF) and (self.flags.get(FLAG_SF) == self.flags.get(FLAG_OF)))

    def op_jp(self, byte, info):
        self._jump_short(self.flags.get(FLAG_PF))

    def op_jnp(self, byte, info):
        self._jump_short(not self.flags.get(FLAG_PF))

    def _loop_short(self, cond):
        self._reg16['CX'] = (self._reg16['CX'] - 1) & 0xFFFF
        disp = self.fetch_short()
        if cond and self._reg16['CX'] != 0:
            self.ip = (self.ip + disp) & 0xFFFF

    def op_loop(self, byte, info):
        self._loop_short(True)

    def op_loope(self, byte, info):
        self._loop_short(self.flags.get(FLAG_ZF))

    def op_loopne(self, byte, info):
        self._loop_short(not self.flags.get(FLAG_ZF))

    def op_jcxz(self, byte, info):
        self._jump_short(self._reg16['CX'] == 0)

    def op_test(self, byte, info):
        modrm = self.fetch()
        mod, reg, rm = decode_modrm(modrm)
        size = 1 if byte == 0x84 else 2
        a = self.read_ea(mod, reg, size)
        b = self.read_ea(mod, rm, size)
        result = a & b
        self.set_flags_logic(result, size * 8)

    def op_xchg(self, byte, info):
        if byte in range(0x91, 0x98):
            reg = REG16_NAMES[byte - 0x91]
            self._reg16['AX'], self._reg16[reg] = self._reg16[reg], self._reg16['AX']
        elif byte in (0x86, 0x87):
            modrm = self.fetch()
            mod, reg, rm = decode_modrm(modrm)
            size = 1 if byte == 0x86 else 2
            a = self.read_ea(mod, reg, size)
            b = self.read_ea(mod, rm, size)
            self.write_ea(mod, reg, b, size)
            self.write_ea(mod, rm, a, size)

    def op_in(self, byte, info):
        if byte == 0xE4:
            port = self.fetch()
            self.set_reg8('AL', self.bus.bios.inb(port))
        elif byte == 0xE5:
            port = self.fetch()
            self._reg16['AX'] = self.bus.bios.inw(port)
        elif byte == 0xEC:
            self.set_reg8('AL', self.bus.bios.inb(self._reg16['DX']))
        elif byte == 0xED:
            self._reg16['AX'] = self.bus.bios.inw(self._reg16['DX'])

    def op_out(self, byte, info):
        if byte == 0xE6:
            port = self.fetch()
            self.bus.bios.outb(port, self.get_reg8('AL'))
        elif byte == 0xE7:
            port = self.fetch()
            self.bus.bios.outw(port, self._reg16['AX'])
        elif byte == 0xEE:
            self.bus.bios.outb(self._reg16['DX'], self.get_reg8('AL'))
        elif byte == 0xEF:
            self.bus.bios.outw(self._reg16['DX'], self._reg16['AX'])

    def add_instruction(self, name, handler):
        self._custom_instructions[name] = handler

    def run(self, steps=0):
        if steps == 0:
            while not self.halted:
                self.step()
        else:
            for _ in range(steps):
                if self.halted:
                    break
                self.step()

    def __repr__(self):
        regs = ', '.join(f'{r}={self._reg16[r]:04X}' for r in ['AX', 'BX', 'CX', 'DX'])
        segs = ', '.join(f'{s}={self._seg[s]:04X}' for s in ['CS', 'DS', 'ES', 'SS'])
        return f'CPU({regs}, SP={self._reg16["SP"]:04X}, IP={self.ip:04X}, {segs}, FLAGS={self.flags.value:04X})'


class Flags:
    def __init__(self):
        self.value = 0x0002

    def get(self, flag):
        return bool(self.value & flag)

    def set(self, flag, state):
        if state:
            self.value |= flag
        else:
            self.value &= ~flag

    def to_dict(self):
        return {
            'CF': self.get(FLAG_CF),
            'PF': self.get(FLAG_PF),
            'AF': self.get(FLAG_AF),
            'ZF': self.get(FLAG_ZF),
            'SF': self.get(FLAG_SF),
            'IF': self.get(FLAG_IF),
            'DF': self.get(FLAG_DF),
            'OF': self.get(FLAG_OF),
        }

    def __repr__(self):
        parts = [k for k, v in self.to_dict().items() if v]
        return f"FLAGS({'|'.join(parts) if parts else 'none'})"
