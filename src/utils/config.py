import json
import os

DEFAULT_CONFIG = {
    'cpu': {
        'speed': 1000,
        'debug': False,
    },
    'vga': {
        'scale': 2,
        'fullscreen': False,
    },
    'sound': {
        'enabled': True,
        'volume': 0.5,
    },
    'keyboard': {
        'repeat_rate': 30,
        'repeat_delay': 500,
    },
    'system': {
        'boot_device': 'floppy',
        'boot_delay': 1000,
    },
    'general': {
        'language': 'en',
        'theme': 'dark',
    },
}


class Config:
    def __init__(self, path=None):
        self.path = path or os.path.join(os.path.dirname(__file__), '..', '..', 'config.json')
        self.data = dict(DEFAULT_CONFIG)
        self.load()

    def get(self, section, key, default=None):
        if section in self.data and key in self.data[section]:
            return self.data[section][key]
        if default is not None:
            return default
        return DEFAULT_CONFIG.get(section, {}).get(key)

    def set(self, section, key, value):
        if section not in self.data:
            self.data[section] = {}
        self.data[section][key] = value

    def load(self):
        try:
            if os.path.exists(self.path):
                with open(self.path, 'r') as f:
                    loaded = json.load(f)
                    for section, values in loaded.items():
                        if section in self.data:
                            self.data[section].update(values)
                        else:
                            self.data[section] = values
        except (json.JSONDecodeError, IOError):
            pass

    def save(self):
        try:
            with open(self.path, 'w') as f:
                json.dump(self.data, f, indent=2)
        except IOError:
            pass

    def reset(self):
        self.data = dict(DEFAULT_CONFIG)
