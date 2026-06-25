import sys
import os
import pygame

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.core.bus import Bus
from src.core.cpu import CPU
from .components import VGAPanel, DebugPanel, TerminalPanel
from .styles import DARK_THEME

FPS = 60
VGA_SCALE = 2
TEXT_W = 80 * 8
TEXT_H = 25 * 16
GFX_W = 320
GFX_H = 200


class MainWindow:
    def __init__(self, width=1024, height=600, debug=True):
        pygame.init()
        self.width = width
        self.height = height
        self.running = False
        self.paused = False
        self.clock = pygame.time.Clock()
        self.flags = pygame.RESIZABLE
        self.screen = pygame.display.set_mode((width, height), self.flags)
        pygame.display.set_caption('PyVM - Virtual Machine')

        self.bus = Bus()
        self.cpu = CPU(self.bus)
        self.bus.bios.install(self.cpu)
        self.bus.boot()
        self.cpu.halted = True

        vga_w = TEXT_W * VGA_SCALE if self.bus.vga.mode == self.bus.vga.MODE_TEXT else GFX_W * VGA_SCALE
        vga_h = TEXT_H * VGA_SCALE if self.bus.vga.mode == self.bus.vga.MODE_TEXT else GFX_H * VGA_SCALE
        self.vga_panel = VGAPanel(10, 10, vga_w, vga_h)

        debug_x = 10 + vga_w + 10
        self.debug_panel = DebugPanel(debug_x, 10, width - debug_x - 10, height // 2 - 15)
        self.terminal_panel = TerminalPanel(debug_x, height // 2 + 5, width - debug_x - 10, height // 2 - 15)

        self.theme = DARK_THEME
        self.debug_font = pygame.font.SysFont(self.theme.font_name, self.theme.font_size)
        self.title_font = pygame.font.SysFont(self.theme.font_name, 18, bold=True)

        self.cpu_speed = 1000
        self.instructions_per_frame = 100
        self._key_map = {}
        self._init_keymap()

    def _init_keymap(self):
        import pygame
        self._key_map = {
            pygame.K_ESCAPE: 0x01, pygame.K_1: 0x02, pygame.K_2: 0x03,
            pygame.K_3: 0x04, pygame.K_4: 0x05, pygame.K_5: 0x06,
            pygame.K_6: 0x07, pygame.K_7: 0x08, pygame.K_8: 0x09,
            pygame.K_9: 0x0A, pygame.K_0: 0x0B, pygame.K_MINUS: 0x0C,
            pygame.K_EQUALS: 0x0D, pygame.K_BACKSPACE: 0x0E, pygame.K_TAB: 0x0F,
            pygame.K_q: 0x10, pygame.K_w: 0x11, pygame.K_e: 0x12,
            pygame.K_r: 0x13, pygame.K_t: 0x14, pygame.K_y: 0x15,
            pygame.K_u: 0x16, pygame.K_i: 0x17, pygame.K_o: 0x18,
            pygame.K_p: 0x19, pygame.K_LEFTBRACKET: 0x1A, pygame.K_RIGHTBRACKET: 0x1B,
            pygame.K_RETURN: 0x1C, pygame.K_a: 0x1E, pygame.K_s: 0x1F,
            pygame.K_d: 0x20, pygame.K_f: 0x21, pygame.K_g: 0x22,
            pygame.K_h: 0x23, pygame.K_j: 0x24, pygame.K_k: 0x25,
            pygame.K_l: 0x26, pygame.K_SEMICOLON: 0x27,
            pygame.K_QUOTE: 0x28, pygame.K_BACKQUOTE: 0x29,
            pygame.K_BACKSLASH: 0x2B, pygame.K_z: 0x2C, pygame.K_x: 0x2D,
            pygame.K_c: 0x2E, pygame.K_v: 0x2F, pygame.K_b: 0x30,
            pygame.K_n: 0x31, pygame.K_m: 0x32, pygame.K_COMMA: 0x33,
            pygame.K_PERIOD: 0x34, pygame.K_SLASH: 0x35,
            pygame.K_SPACE: 0x39,
            pygame.K_UP: 0x48, pygame.K_DOWN: 0x50,
            pygame.K_LEFT: 0x4B, pygame.K_RIGHT: 0x4D,
            pygame.K_HOME: 0x47, pygame.K_END: 0x4F,
            pygame.K_PAGEUP: 0x49, pygame.K_PAGEDOWN: 0x51,
            pygame.K_INSERT: 0x52, pygame.K_DELETE: 0x53,
            pygame.K_LSHIFT: 0x2A, pygame.K_RSHIFT: 0x36,
            pygame.K_LCTRL: 0x1D, pygame.K_LALT: 0x38,
        }

    def reset(self):
        self.bus.boot()
        self.cpu.reset()
        self.bus.bios.install(self.cpu)
        self.cpu.halted = True
        self.paused = False

    def load_binary(self, data, addr=0x7C00):
        self.bus.memory.load(data, addr)
        self.cpu.set_seg('CS', 0x0000)
        self.cpu.set_seg('DS', 0x0000)
        self.cpu.ip = addr

    def load_program(self, path, addr=0x7C00):
        with open(path, 'rb') as f:
            data = f.read()
        self.load_binary(data, addr)

    def run_asm(self, source):
        from src.software.assembler import assemble
        code = assemble(source)
        self.load_binary(code, 0x7C00)

    def run_basic(self, source):
        from src.software.basic import BASICInterpreter
        basic = BASICInterpreter()
        return basic.run()

    def run(self):
        self.running = True
        while self.running:
            self._handle_events()
            if not self.paused:
                self._update()
            self._render()
            self.clock.tick(FPS)
        pygame.quit()

    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                self._handle_keydown(event)
            elif event.type == pygame.KEYUP:
                self._handle_keyup(event)
            elif event.type == pygame.VIDEORESIZE:
                self.width, self.height = event.size
                self.screen = pygame.display.set_mode((self.width, self.height), self.flags)
                self._layout_panels()
            self.debug_panel.handle_event(event)
            self.terminal_panel.handle_event(event)

    def _handle_keydown(self, event):
        import pygame
        if event.key == pygame.K_F1:
            self.reset()
        elif event.key == pygame.K_F2:
            self.paused = not self.paused
        elif event.key == pygame.K_F3:
            self.cpu.step()
        elif event.key == pygame.K_F5:
            self.cpu_speed = min(100000, self.cpu_speed * 2)
        elif event.key == pygame.K_F6:
            self.cpu_speed = max(100, self.cpu_speed // 2)
        elif event.key == pygame.K_F11:
            pygame.display.toggle_fullscreen()
        elif event.key == pygame.K_F12:
            self._save_screenshot()
        scancode = self._key_map.get(event.key)
        if scancode:
            self.bus.keyboard.press_key(scancode)

    def _handle_keyup(self, event):
        scancode = self._key_map.get(event.key)
        if scancode:
            self.bus.keyboard.release_key(scancode)

    def _update(self):
        self.bus.tick()
        self._run_cpu()

    def _run_cpu(self):
        for _ in range(self.instructions_per_frame):
            if not self.cpu.halted:
                self.cpu.step()
            else:
                break

    def _render(self):
        self.screen.fill(self.theme.bg)
        vga_surface = self.bus.get_vga_surface()
        self.draw_title_bar()
        self.vga_panel.render(self.screen, vga_surface)
        cpu_state = self._get_cpu_state()
        self.debug_panel.render(self.screen, cpu_state, self.theme)
        self.terminal_panel.render(self.screen, self.theme)
        self._draw_status_bar()
        pygame.display.flip()

    def draw_title_bar(self):
        title = f'PyVM - IP={self.cpu.ip:04X} CS={self.cpu._seg["CS"]:04X}'
        if self.paused:
            title += ' [PAUSED]'
        label = self.title_font.render(title, True, self.theme.accent)
        self.screen.blit(label, (5, 2))

    def _draw_status_bar(self):
        import pygame
        bar_rect = pygame.Rect(0, self.height - 20, self.width, 20)
        pygame.draw.rect(self.screen, self.theme.panel_bg, bar_rect)
        status = f'CPU: {self.cpu_speed} inst/s | INSTR: {self.cpu.instruction_count} | SPEED: {self.instructions_per_frame} ipf'
        label = self.debug_font.render(status, True, self.theme.fg)
        self.screen.blit(label, (5, self.height - 18))
        label = self.debug_font.render(f'FPS: {int(self.clock.get_fps())}', True, self.theme.accent)
        self.screen.blit(label, (self.width - 80, self.height - 18))

    def _layout_panels(self):
        vga_w = TEXT_W * VGA_SCALE if self.bus.vga.mode == self.bus.vga.MODE_TEXT else GFX_W * VGA_SCALE
        vga_h = TEXT_H * VGA_SCALE if self.bus.vga.mode == self.bus.vga.MODE_TEXT else GFX_H * VGA_SCALE
        self.vga_panel.rect = pygame.Rect(10, 25, vga_w, vga_h)
        debug_x = 10 + vga_w + 10
        debug_w = max(200, self.width - debug_x - 10)
        self.debug_panel.rect = pygame.Rect(debug_x, 25, debug_w, self.height // 2 - 30)
        self.terminal_panel.rect = pygame.Rect(debug_x, self.height // 2 + 5, debug_w, self.height // 2 - 30)

    def _get_cpu_state(self):
        return {
            'regs': {r: self.cpu._reg16[r] for r in ['AX', 'BX', 'CX', 'DX', 'SP', 'BP', 'SI', 'DI']},
            'segs': {s: self.cpu._seg[s] for s in ['CS', 'DS', 'ES', 'SS']},
            'ip': self.cpu.ip,
            'flags': self.cpu.flags.to_dict(),
            'disasm': '',
        }

    def _save_screenshot(self):
        try:
            timestamp = __import__('datetime').datetime.now().strftime('%Y%m%d_%H%M%S')
            path = f'pyvm_screenshot_{timestamp}.png'
            pygame.image.save(self.screen, path)
        except Exception:
            pass
