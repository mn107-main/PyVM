import math
import struct
from collections import deque

SAMPLE_RATE = 44100
AMP = 0.3
MAX_SAMPLES = SAMPLE_RATE // 60


class SoundChip:
    def __init__(self):
        self.registers = bytearray(256)
        self.enabled = True
        self.master_volume = 0xFF
        self._output = deque(maxlen=MAX_SAMPLES * 3)
        self._phase = [0.0, 0.0, 0.0]
        self._freq = [0.0, 0.0, 0.0]
        self._sample_count = 0
        self._pending_samples = bytearray()

    def reset(self):
        self.registers = bytearray(256)
        self._phase = [0.0, 0.0, 0.0]
        self._freq = [0.0, 0.0, 0.0]
        self._sample_count = 0
        self._pending_samples = bytearray()
        self._output.clear()

    def tick(self):
        if not self.enabled:
            return
        self._sample_count += 1
        for ch in range(3):
            base = ch * 2
            freq_raw = self.registers[base] | (self.registers[base + 1] << 8) if base + 1 < 256 else 0
            if freq_raw > 0:
                self._freq[ch] = 1193180.0 / freq_raw
            vol = self.registers[0x80 + ch] & 0x0F
            waveform = self.registers[0x90 + ch] & 0x03
            if freq_raw > 0 and vol > 0:
                self._phase[ch] += self._freq[ch] / SAMPLE_RATE
                if waveform == 0:
                    val = math.sin(2 * math.pi * self._phase[ch])
                elif waveform == 1:
                    val = 1.0 if (self._phase[ch] % 1.0) < 0.5 else -1.0
                elif waveform == 2:
                    val = 2.0 * (self._phase[ch] % 1.0) - 1.0
                else:
                    val = 1.0 if self._phase[ch] % 1.0 < 0.1 else -0.1
                val *= (vol / 15.0) * (self.master_volume / 255.0) * AMP
                sample = max(-1.0, min(1.0, val))
                self._output.append(sample)

    def write_reg(self, reg, value):
        if reg < len(self.registers):
            self.registers[reg] = value & 0xFF

    def read_reg(self, reg):
        return self.registers[reg] if reg < len(self.registers) else 0

    def get_audio_buffer(self):
        buf = self._pending_samples[:]
        self._pending_samples = bytearray()
        if not self._output:
            return buf
        count = 0
        while self._output and count < MAX_SAMPLES:
            s = self._output.popleft()
            s16 = int(s * 32767)
            buf.extend(struct.pack('<h', s16))
            buf.extend(struct.pack('<h', s16))
            count += 1
        return buf

    def play_beep(self, freq=440, duration=0.2):
        num_samples = int(SAMPLE_RATE * duration)
        for i in range(num_samples):
            t = i / SAMPLE_RATE
            val = math.sin(2 * math.pi * freq * t) * AMP
            sample = max(-1.0, min(1.0, val))
            if len(self._output) < self._output.maxlen:
                self._output.append(sample)

    def stop(self):
        self._output.clear()
        self._phase = [0.0, 0.0, 0.0]
