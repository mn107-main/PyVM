import re

REG_8 = {'AL': 0, 'CL': 1, 'DL': 2, 'BL': 3, 'AH': 4, 'CH': 5, 'DH': 6, 'BH': 7}
REG_16 = {'AX': 0, 'CX': 1, 'DX': 2, 'BX': 3, 'SP': 4, 'BP': 5, 'SI': 6, 'DI': 7}
SEG_REGS = {'CS': 0x01, 'DS': 0x03, 'ES': 0x00, 'SS': 0x02}

KEYWORDS = {
    'MOV': 0xB8, 'ADD': 0x04, 'SUB': 0x2C, 'CMP': 0x3C,
    'AND': 0x24, 'OR': 0x0C, 'XOR': 0x34,
    'INC': 0x40, 'DEC': 0x48,
    'PUSH': 0x50, 'POP': 0x58,
    'JMP': 0xEB, 'CALL': 0xE8, 'RET': 0xC3,
    'INT': 0xCD, 'NOP': 0x90, 'HLT': 0xF4,
    'JZ': 0x74, 'JNZ': 0x75, 'JC': 0x72, 'JNC': 0x73,
    'JO': 0x70, 'JNO': 0x71, 'JS': 0x78, 'JNS': 0x79,
    'JB': 0x72, 'JAE': 0x73, 'JE': 0x74, 'JNE': 0x75,
    'JBE': 0x76, 'JA': 0x77, 'JL': 0x7C, 'JGE': 0x7D,
    'JLE': 0x7E, 'JG': 0x7F,
    'CLC': 0xF8, 'STC': 0xF9, 'CLI': 0xFA, 'STI': 0xFB,
    'CLD': 0xFC, 'STD': 0xFD, 'CMC': 0xF5,
    'LOOP': 0xE2, 'LOOPE': 0xE1, 'LOOPNE': 0xE0, 'JCXZ': 0xE3,
    'NOT': 0xF6, 'NEG': 0xF6, 'MUL': 0xF6, 'IMUL': 0xF6,
    'DIV': 0xF6, 'IDIV': 0xF6,
}

DIRECTIVES = ['DB', 'DW', 'ORG', 'END', 'DB', 'DW']


class Assembler:
    def __init__(self):
        self.output = bytearray()
        self.labels = {}
        self.unresolved = []
        self.origin = 0
        self.bytes_count = 0

    def assemble(self, source):
        self.output = bytearray()
        self.labels = {}
        self.unresolved = []
        self.origin = 0
        self.bytes_count = 0
        lines = source.split('\n')
        self._first_pass(lines)
        self._second_pass(lines)
        return bytes(self.output)

    def _first_pass(self, lines):
        ip = self.origin
        for line in lines:
            line = self._clean(line)
            if not line:
                continue
            if ':' in line and not line.startswith(' '):
                parts = line.split(':', 1)
                label = parts[0].strip().upper()
                self.labels[label] = ip
                line = parts[1].strip() if len(parts) > 1 else ''
                if not line:
                    continue
            tokens = self._tokenize(line)
            if not tokens:
                continue
            if tokens[0] == 'ORG':
                ip = self._parse_number(tokens[1])
                self.origin = ip
                continue
            elif tokens[0] in ('DB', 'DW'):
                for t in tokens[1:]:
                    if tokens[0] == 'DB':
                        if t.startswith("'") and t.endswith("'"):
                            ip += len(t) - 2
                        elif t.startswith('"') and t.endswith('"'):
                            ip += len(t) - 2
                        else:
                            ip += 1
                    else:
                        ip += 2
                continue
            ip += self._instruction_size(tokens)
            self.bytes_count = ip - self.origin

    def _second_pass(self, lines):
        ip = self.origin
        for line in lines:
            line = self._clean(line)
            if not line:
                continue
            if ':' in line and not line.startswith(' '):
                parts = line.split(':', 1)
                line = parts[1].strip() if len(parts) > 1 else ''
                if not line:
                    continue
            tokens = self._tokenize(line)
            if not tokens:
                continue
            if tokens[0] == 'ORG':
                ip = self._parse_number(tokens[1])
                continue
            elif tokens[0] in ('DB', 'DW'):
                for val_str in tokens[1:]:
                    if tokens[0] == 'DB':
                        if (val_str.startswith("'") and val_str.endswith("'")) or \
                           (val_str.startswith('"') and val_str.endswith('"')):
                            for ch in val_str[1:-1]:
                                self.output.append(ord(ch))
                                ip += 1
                        else:
                            val = self._parse_number(val_str)
                            self.output.append(val & 0xFF)
                            ip += 1
                    else:
                        val = self._parse_number(val_str)
                        self.output.extend([val & 0xFF, (val >> 8) & 0xFF])
                        ip += 2
                continue
            code = self._encode(tokens, ip)
            self.output.extend(code)
            ip += len(code)

    def _clean(self, line):
        line = line.split(';')[0].strip()
        return re.sub(r'\s+', ' ', line)

    def _tokenize(self, line):
        if not line:
            return []
        tokens = []
        parts = line.split()
        for p in parts:
            p = p.strip()
            if not p:
                continue
            if ',' in p:
                sub = p.split(',')
                for s in sub:
                    s = s.strip()
                    if s:
                        tokens.append(s)
            else:
                tokens.append(p)
        return tokens

    def _parse_number(self, s):
        s = s.strip().upper()
        if s.startswith('0X'):
            return int(s, 16)
        elif s.startswith('0B'):
            return int(s, 2)
        elif s.startswith("'"):
            return ord(s[1])
        elif s.startswith('"'):
            return ord(s[1])
        elif s in self.labels:
            return self.labels[s]
        elif s in REG_16 or s in REG_8 or s in SEG_REGS:
            return 0
        try:
            return int(s)
        except ValueError:
            return 0

    def _instruction_size(self, tokens):
        mnemonic = tokens[0].upper()
        if mnemonic in ('NOP', 'HLT', 'CLC', 'STC', 'CLI', 'STI', 'CLD', 'STD', 'CMC', 'RET'):
            return 1
        if mnemonic in ('RET', 'IRET', 'INT3'):
            return 1
        if mnemonic in ('PUSH', 'POP', 'INC', 'DEC', 'NOT', 'NEG'):
            return 2
        if mnemonic == 'INT':
            return 2
        if mnemonic == 'JMP':
            return 2
        if mnemonic in ('JZ', 'JNZ', 'JC', 'JNC', 'JO', 'JNO', 'JS', 'JNS',
                        'JB', 'JAE', 'JE', 'JNE', 'JBE', 'JA', 'JL', 'JGE', 'JLE', 'JG',
                        'LOOP', 'LOOPE', 'LOOPNE', 'JCXZ'):
            return 2
        if mnemonic in ('CALL', 'JMP'):
            if len(tokens) > 1 and tokens[1].startswith('['):
                return 3
            return 3
        if mnemonic in ('MOV', 'ADD', 'SUB', 'CMP', 'AND', 'OR', 'XOR'):
            if len(tokens) >= 3:
                dst = tokens[1].upper()
                src = tokens[2].upper()
                if dst in REG_16 and src in REG_16:
                    return 2
                if dst in REG_8 and src in REG_8:
                    return 2
                if dst in REG_16:
                    return 3 if src not in REG_16 else 2
                if dst in REG_8:
                    return 2 if src in REG_8 else 3
            return 3
        return 3

    def _encode(self, tokens, ip):
        mnemonic = tokens[0].upper()
        result = bytearray()
        if mnemonic in ('NOP', 'HLT', 'CLC', 'STC', 'CLI', 'STI', 'CLD', 'STD', 'CMC'):
            result.append(KEYWORDS[mnemonic])
            return result
        if mnemonic == 'RET':
            result.append(0xC3)
            return result
        if mnemonic == 'IRET':
            result.append(0xCF)
            return result
        if mnemonic == 'INT3':
            result.append(0xCC)
            return result
        if mnemonic == 'INT':
            result.append(0xCD)
            num = self._parse_number(tokens[1])
            result.append(num & 0xFF)
            return result
        if mnemonic in ('INC', 'DEC', 'PUSH', 'POP'):
            base = {'INC': 0x40, 'DEC': 0x48, 'PUSH': 0x50, 'POP': 0x58}
            reg_name = tokens[1].upper()
            if reg_name in REG_16:
                result.append(base[mnemonic] + REG_16[reg_name])
            elif reg_name in REG_8:
                modrm = (3 << 6) | (REG_8[reg_name] & 7)
                if mnemonic == 'INC':
                    result.extend([0xFE, modrm])
                elif mnemonic == 'DEC':
                    result.extend([0xFE, modrm | 0x08])
                else:
                    result.extend([0xFF, modrm | (6 if mnemonic == 'PUSH' else 0)])
            return result
        if mnemonic == 'JMP':
            target = tokens[1].upper()
            if target in self.labels:
                offset = self.labels[target] - (ip + 2)
                if -128 <= offset <= 127:
                    result.extend([0xEB, offset & 0xFF])
                else:
                    result.extend([0xE9, offset & 0xFF, (offset >> 8) & 0xFF])
            else:
                result.extend([0xEB, 0x00])
                self.unresolved.append((len(result) - 1, target, ip))
            return result
        if mnemonic in ('JZ', 'JNZ', 'JC', 'JNC', 'JO', 'JNO', 'JS', 'JNS',
                        'JB', 'JAE', 'JE', 'JNE', 'JBE', 'JA', 'JL', 'JGE', 'JLE', 'JG',
                        'LOOP', 'LOOPE', 'LOOPNE', 'JCXZ'):
            target = tokens[1].upper()
            result.append(KEYWORDS[mnemonic])
            if target in self.labels:
                offset = self.labels[target] - (ip + 2)
                result.append(offset & 0xFF)
            else:
                result.append(0x00)
                self.unresolved.append((len(result), target, ip))
            return result
        if mnemonic in ('MOV', 'ADD', 'SUB', 'CMP', 'AND', 'OR', 'XOR'):
            return self._encode_alu(mnemonic, tokens, ip)
        return result

    def _encode_alu(self, mnemonic, tokens, ip):
        result = bytearray()
        dst = tokens[1].upper()
        src = tokens[2].upper() if len(tokens) > 2 else ''
        imm = self._parse_number(src) if src and src not in REG_16 and src not in REG_8 and src not in SEG_REGS else None
        key_map = {'MOV': 0xB8, 'ADD': 0x04, 'SUB': 0x2C, 'CMP': 0x3C,
                   'AND': 0x24, 'OR': 0x0C, 'XOR': 0x34}
        if dst == 'AL' and imm is not None:
            result.append(key_map[mnemonic])
            result.append(imm & 0xFF)
            return result
        if dst == 'AX' and imm is not None:
            if mnemonic == 'MOV':
                result.extend([0xB8, imm & 0xFF, (imm >> 8) & 0xFF])
            else:
                result.append(key_map[mnemonic] + 1)
                result.extend([imm & 0xFF, (imm >> 8) & 0xFF])
            return result
        if dst in REG_8 and imm is not None:
            base = {'MOV': 0xB0, 'ADD': 0x80, 'SUB': 0x80, 'CMP': 0x80,
                    'AND': 0x80, 'OR': 0x80, 'XOR': 0x80}[mnemonic]
            sub_code = {'MOV': 0, 'ADD': 0, 'SUB': 5, 'CMP': 7,
                        'AND': 4, 'OR': 1, 'XOR': 6}[mnemonic]
            if mnemonic == 'MOV':
                result.append(base + REG_8[dst])
                result.append(imm & 0xFF)
            else:
                modrm = (3 << 6) | (sub_code << 3) | REG_8[dst]
                result.append(base)
                result.append(modrm)
                result.append(imm & 0xFF)
            return result
        if dst in REG_16 and imm is not None:
            if mnemonic == 'MOV':
                result.append(key_map[mnemonic] + REG_16[dst])
                result.extend([imm & 0xFF, (imm >> 8) & 0xFF])
            else:
                modrm = (3 << 6) | (0 << 3) | REG_16[dst]
                rm = REG_16[dst]
                modrm = (3 << 6) | (rm & 7)
                result.extend([0x81, modrm, imm & 0xFF, (imm >> 8) & 0xFF])
            return result
        if dst in REG_16 and src in REG_16:
            op_map = {
                'MOV': (0x89, 0x8B),
                'ADD': (0x01, 0x01),
                'SUB': (0x29, 0x29),
                'CMP': (0x39, 0x39),
                'AND': (0x21, 0x21),
                'OR': (0x09, 0x09),
                'XOR': (0x31, 0x31),
            }
            opcode = op_map[mnemonic][0]
            modrm = (3 << 6) | (REG_16[src] << 3) | REG_16[dst]
            result.extend([opcode, modrm])
            return result
        if dst in REG_8 and src in REG_8:
            op_map = {
                'MOV': (0x88, 0x8A),
                'ADD': (0x00, 0x00),
                'SUB': (0x28, 0x28),
                'CMP': (0x38, 0x38),
                'AND': (0x20, 0x20),
                'OR': (0x08, 0x08),
                'XOR': (0x30, 0x30),
            }
            opcode = op_map[mnemonic][0]
            modrm = (3 << 6) | (REG_8[src] << 3) | REG_8[dst]
            result.extend([opcode, modrm])
            return result
        return result


def assemble(source):
    asm = Assembler()
    return asm.assemble(source)
