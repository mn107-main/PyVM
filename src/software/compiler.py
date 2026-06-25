import re

TOKEN_TYPES = {
    'MOV': 'MOV', 'ADD': 'ADD', 'SUB': 'SUB', 'CMP': 'CMP',
    'AND': 'AND', 'OR': 'OR', 'XOR': 'XOR',
    'INC': 'INC', 'DEC': 'DEC', 'PUSH': 'PUSH', 'POP': 'POP',
    'JMP': 'JMP', 'CALL': 'CALL', 'RET': 'RET',
    'INT': 'INT', 'NOP': 'NOP', 'HLT': 'HLT',
    'JZ': 'JZ', 'JNZ': 'JNZ', 'JC': 'JC', 'JNC': 'JNC',
    'LOOP': 'LOOP',
    'DB': 'DB', 'DW': 'DW', 'ORG': 'ORG', 'END': 'END',
}


class Compiler:
    def __init__(self):
        self.symbols = {}
        self.strings = {}
        self.output = bytearray()
        self.current_addr = 0

    def compile(self, source):
        self.output = bytearray()
        self.symbols = {}
        self.strings = {}
        self.current_addr = 0
        from .assembler import Assembler
        asm = Assembler()
        bytes_code = asm.assemble(source)
        self.output = bytearray(bytes_code)
        return bytes(self.output)

    def _tokenize(self, text):
        tokens = []
        patterns = [
            (r'"[^"]*"', 'STRING'),
            (r"'[^']*'", 'STRING'),
            (r'[A-Za-z_]\w*', 'IDENT'),
            (r'[0-9]+', 'NUMBER'),
            (r'[\(\),:;+\-*/]', 'SYMBOL'),
            (r'\s+', 'WS'),
        ]
        pos = 0
        while pos < len(text):
            match = None
            for pattern, tok_type in patterns:
                m = re.match(pattern, text[pos:])
                if m:
                    if tok_type != 'WS':
                        tokens.append((tok_type, m.group()))
                    pos += m.end()
                    match = True
                    break
            if not match:
                pos += 1
        return tokens


def compile_source(source):
    c = Compiler()
    return c.compile(source)
