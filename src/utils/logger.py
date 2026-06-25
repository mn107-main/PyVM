import os
import datetime


class Logger:
    LEVELS = {'DEBUG': 0, 'INFO': 1, 'WARN': 2, 'ERROR': 3}

    def __init__(self, name='PyVM', level='INFO'):
        self.name = name
        self.level = self.LEVELS.get(level.upper(), 1)
        self.log_file = None
        self.buffer = []

    def set_file(self, path):
        self.log_file = path
        os.makedirs(os.path.dirname(path), exist_ok=True)

    def log(self, level, message):
        if self.LEVELS.get(level, 0) >= self.level:
            timestamp = datetime.datetime.now().strftime('%H:%M:%S')
            line = f'[{timestamp}] [{level:5s}] [{self.name}] {message}'
            print(line)
            self.buffer.append(line)
            if self.log_file:
                try:
                    with open(self.log_file, 'a') as f:
                        f.write(line + '\n')
                except IOError:
                    pass

    def debug(self, msg):
        self.log('DEBUG', msg)

    def info(self, msg):
        self.log('INFO', msg)

    def warn(self, msg):
        self.log('WARN', msg)

    def error(self, msg):
        self.log('ERROR', msg)

    def get_buffer(self):
        return '\n'.join(self.buffer)

    def clear(self):
        self.buffer = []
