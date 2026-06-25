class Theme:
    def __init__(self, name, colors):
        self.name = name
        self.bg = colors.get('bg', (0, 0, 0))
        self.fg = colors.get('fg', (200, 200, 200))
        self.accent = colors.get('accent', (0, 120, 215))
        self.panel_bg = colors.get('panel_bg', (20, 20, 20))
        self.panel_border = colors.get('panel_border', (60, 60, 60))
        self.register = colors.get('register', (86, 156, 214))
        self.mnemonic = colors.get('mnemonic', (197, 134, 192))
        self.number = colors.get('number', (181, 206, 168))
        self.string = colors.get('string', (206, 145, 120))
        self.comment = colors.get('comment', (106, 153, 85))
        self.error = colors.get('error', (255, 0, 0))
        self.warning = colors.get('warning', (255, 170, 0))
        self.cursor = colors.get('cursor', (255, 255, 255))
        self.selection = colors.get('selection', (51, 51, 51))
        self.font_name = colors.get('font_name', 'Consolas')
        self.font_size = colors.get('font_size', 14)

DARK_THEME = Theme('dark', {
    'bg': (12, 12, 12),
    'fg': (204, 204, 204),
    'accent': (0, 120, 215),
    'panel_bg': (18, 18, 18),
    'panel_border': (40, 40, 40),
    'register': (86, 156, 214),
    'mnemonic': (197, 134, 192),
    'number': (181, 206, 168),
    'string': (206, 145, 120),
    'comment': (106, 153, 85),
    'error': (241, 76, 76),
    'warning': (255, 170, 0),
    'cursor': (255, 255, 255),
    'selection': (51, 51, 51),
})

LIGHT_THEME = Theme('light', {
    'bg': (255, 255, 255),
    'fg': (30, 30, 30),
    'accent': (0, 102, 204),
    'panel_bg': (245, 245, 245),
    'panel_border': (200, 200, 200),
    'register': (0, 0, 180),
    'mnemonic': (160, 70, 160),
    'number': (0, 128, 0),
    'string': (180, 80, 0),
    'comment': (0, 128, 0),
    'error': (200, 0, 0),
    'warning': (200, 130, 0),
    'cursor': (0, 0, 0),
    'selection': (173, 214, 255),
})
