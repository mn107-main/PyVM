SCANCODES = {
    0x10: ('q', 'Q'), 0x11: ('w', 'W'), 0x12: ('e', 'E'), 0x13: ('r', 'R'),
    0x14: ('t', 'T'), 0x15: ('y', 'Y'), 0x16: ('u', 'U'), 0x17: ('i', 'I'),
    0x18: ('o', 'O'), 0x19: ('p', 'P'), 0x1A: ('[', '{'), 0x1B: (']', '}'),
    0x1E: ('a', 'A'), 0x1F: ('s', 'S'), 0x20: ('d', 'D'), 0x21: ('f', 'F'),
    0x22: ('g', 'G'), 0x23: ('h', 'H'), 0x24: ('j', 'J'), 0x25: ('k', 'K'),
    0x26: ('l', 'L'), 0x27: (';', ':'), 0x28: ("'", '"'), 0x29: ('`', '~'),
    0x2B: ('\\', '|'), 0x2C: ('z', 'Z'), 0x2D: ('x', 'X'), 0x2E: ('c', 'C'),
    0x2F: ('v', 'V'), 0x30: ('b', 'B'), 0x31: ('n', 'N'), 0x32: ('m', 'M'),
    0x33: (',', '<'), 0x34: ('.', '>'), 0x35: ('/', '?'),
    0x39: (' ', ' '),
    0x02: ('1', '!'), 0x03: ('2', '@'), 0x04: ('3', '#'), 0x05: ('4', '$'),
    0x06: ('5', '%'), 0x07: ('6', '^'), 0x08: ('7', '&'), 0x09: ('8', '*'),
    0x0A: ('9', '('), 0x0B: ('0', ')'),
    0x0C: ('-', '_'), 0x0D: ('=', '+'),
    0x0E: ('\b', '\b'), 0x0F: ('\t', '\t'),
    0x1C: ('\n', '\n'), 0x01: ('\x1b', '\x1b'),
}

SPECIAL_SCANCODES = {
    0x47: ('HOME',), 0x48: ('UP',), 0x49: ('PGUP',),
    0x4B: ('LEFT',), 0x4D: ('RIGHT',),
    0x4F: ('END',), 0x50: ('DOWN',), 0x51: ('PGDN',),
    0x52: ('INS',), 0x53: ('DEL',),
}

KEYS_ALL = {**SCANCODES, **SPECIAL_SCANCODES}


class Keyboard:
    def __init__(self):
        self.buffer = bytearray(32)
        self.head = 0
        self.tail = 0
        self.max_size = 32
        self.shift_pressed = False
        self.ctrl_pressed = False
        self.alt_pressed = False
        self.caps_lock = False
        self.scroll_lock = False
        self.num_lock = False
        self.key_state = {}
        self.last_key = 0

    def reset(self):
        self.head = 0
        self.tail = 0
        self.buffer = bytearray(32)
        self.shift_pressed = False
        self.ctrl_pressed = False
        self.alt_pressed = False
        self.key_state = {}

    def tick(self):
        pass

    def press_key(self, scancode):
        self.last_key = scancode
        self.key_state[scancode] = True
        if scancode == 0x2A or scancode == 0x36:
            self.shift_pressed = True
        elif scancode == 0x1D:
            self.ctrl_pressed = True
        elif scancode == 0x38:
            self.alt_pressed = True
        elif scancode == 0x3A:
            self.caps_lock = not self.caps_lock

        if scancode in SCANCODES:
            ascii_lo, ascii_hi = SCANCODES[scancode]
            use_shift = self.shift_pressed != self.caps_lock
            ascii = ascii_hi if use_shift else ascii_lo
            self._enqueue(ord(ascii))
        elif scancode in SPECIAL_SCANCODES:
            self._enqueue(0x00)
            name = SPECIAL_SCANCODES[scancode][0]
            code = self._special_code(name)
            self._enqueue(code)

    def _special_code(self, name):
        codes = {
            'HOME': 0x47, 'UP': 0x48, 'PGUP': 0x49,
            'LEFT': 0x4B, 'RIGHT': 0x4D,
            'END': 0x4F, 'DOWN': 0x50, 'PGDN': 0x51,
            'INS': 0x52, 'DEL': 0x53,
        }
        return codes.get(name, 0)

    def release_key(self, scancode):
        self.key_state[scancode] = False
        if scancode == 0x2A or scancode == 0x36:
            self.shift_pressed = False
        elif scancode == 0x1D:
            self.ctrl_pressed = False
        elif scancode == 0x38:
            self.alt_pressed = False

    def is_pressed(self, scancode):
        return self.key_state.get(scancode, False)

    def get_char(self):
        if self.head != self.tail:
            ch = self.buffer[self.head]
            self.head = (self.head + 1) % self.max_size
            return ch
        return 0

    def _enqueue(self, ch):
        next_tail = (self.tail + 1) % self.max_size
        if next_tail != self.head:
            self.buffer[self.tail] = ch & 0xFF
            self.tail = next_tail

    def clear_buffer(self):
        self.head = 0
        self.tail = 0

    def buffer_size(self):
        if self.tail >= self.head:
            return self.tail - self.head
        return self.max_size - self.head + self.tail
