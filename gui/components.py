import pygame


class VGAPanel:
    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)

    def render(self, screen, vga_surface):
        if vga_surface:
            scaled = pygame.transform.scale(vga_surface, (self.rect.w, self.rect.h))
            screen.blit(scaled, self.rect)

    def handle_event(self, event):
        pass


class DebugPanel:
    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)
        self.font = None
        self.lines = []
        self.scroll_offset = 0
        self.cpu_state = {}

    def render(self, surface, cpu_state, theme):
        self.cpu_state = cpu_state
        pygame.draw.rect(surface, theme.panel_bg, self.rect)
        pygame.draw.rect(surface, theme.panel_border, self.rect, 1)
        if not self.font:
            self.font = pygame.font.SysFont(theme.font_name, theme.font_size)
        y = self.rect.y + 5
        lines = []
        regs = cpu_state.get('regs', {})
        reg_str = '  '.join(f'{r}={regs.get(r, 0):04X}' for r in ['AX', 'BX', 'CX', 'DX'])
        lines.append(f'REGS: {reg_str}')
        lines.append(f'SP={regs.get("SP", 0):04X}  BP={regs.get("BP", 0):04X}')
        lines.append(f'IP={cpu_state.get("ip", 0):04X}')
        segs = cpu_state.get('segs', {})
        seg_str = '  '.join(f'{s}={segs.get(s, 0):04X}' for s in ['CS', 'DS', 'ES', 'SS'])
        lines.append(f'SEGS: {seg_str}')
        flags = cpu_state.get('flags', {})
        flag_str = ' '.join(k for k, v in flags.items() if v)
        lines.append(f'FLAGS: {flag_str}')
        instr = cpu_state.get('disasm', '')
        if instr:
            lines.append(f'>> {instr}')
        self.lines = lines
        for i, line in enumerate(lines):
            if i >= (self.rect.h - 10) // (theme.font_size + 2):
                break
            color = theme.fg
            if line.startswith('REGS:'):
                color = theme.register
            elif line.startswith('>>'):
                color = theme.mnemonic
            label = self.font.render(line, True, color)
            surface.blit(label, (self.rect.x + 5, y))
            y += theme.font_size + 2

    def handle_event(self, event):
        if event.type == pygame.MOUSEWHEEL:
            self.scroll_offset = max(0, self.scroll_offset - event.y)


class TerminalPanel:
    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)
        self.font = None
        self.buffer = []
        self.input_buffer = ''
        self.cursor_visible = True
        self.cursor_timer = 0

    def write(self, text):
        self.buffer.append(text)
        if len(self.buffer) > 100:
            self.buffer = self.buffer[-100:]

    def render(self, surface, theme):
        pygame.draw.rect(surface, theme.panel_bg, self.rect)
        pygame.draw.rect(surface, theme.panel_border, self.rect, 1)
        if not self.font:
            self.font = pygame.font.SysFont(theme.font_name, theme.font_size)
        y = self.rect.y + 5
        display_lines = self.buffer[-(self.rect.h // (theme.font_size + 2)):]
        for line in display_lines:
            label = self.font.render(line, True, theme.fg)
            surface.blit(label, (self.rect.x + 5, y))
            y += theme.font_size + 2
        prompt = f'$ {self.input_buffer}'
        if self.cursor_visible and pygame.time.get_ticks() % 1000 < 500:
            prompt += '_'
        label = self.font.render(prompt, True, theme.accent)
        surface.blit(label, (self.rect.x + 5, y))

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                self.buffer.append(f'$ {self.input_buffer}')
                self.input_buffer = ''
            elif event.key == pygame.K_BACKSPACE:
                self.input_buffer = self.input_buffer[:-1]
            elif event.unicode:
                self.input_buffer += event.unicode
