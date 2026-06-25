# PyVM — 16-bit Virtual Machine

PyVM — это эмулятор 16-bit x86-совместимой виртуальной машины, написанный на Python с графическим интерфейсом на pygame.

## Возможности

- **CPU**: 16-bit процессор с 8 регистрами (AX–DI), 4 сегментными регистрами (CS–SS), флагами и стеком. Поддерживается 80+ инструкций: MOV, ADD, SUB, CMP, AND, OR, XOR, INC, DEC, PUSH, POP, Jcc, LOOP, CALL/RET, INT, IN/OUT и другие.
- **Память**: 1088KB с сегментной адресацией. Карта памяти: 640KB conventional, 128KB video, 192KB ROM, 64KB BIOS.
- **VGA**: Текстовый режим 80×25 (символы 8×16) и графический режим 320×200×256. Палитра 16 цветов.
- **Keyboard**: PS/2-совместимая клавиатура с 84 сканкодами, поддержкой Shift/Ctrl/Alt/CapsLock и 32-байтным буфером.
- **BIOS**: Прерывания INT 0x10 (видеосервисы), 0x16 (клавиатура), 0x13 (диск), 0x21 (DOS), 0x1A (таймер).
- **Sound**: 3-канальный звуковой чип с 4 формами волны (синус, меандр, пила, шум), 44.1 кГц.
- **Assembler**: Двухпроходный ассемблер с поддержкой ~40 мнемоник, DB/DW/ORG, меток и автоматическим разрешением ссылок.
- **BASIC**: Интерпретатор BASIC с PRINT, INPUT, LET, IF/THEN, FOR/NEXT, GOTO, GOSUB, арифметикой, встроенными функциями (RND, INT, ABS, SGN, SQR).
- **Debugger**: Пошаговое исполнение, брейкпоинты, дамп памяти, дизассемблер, стек.
- **GUI**: Интерфейс на pygame с VGA-экраном, панелью отладки (регистры/флаги/IP), терминалом и управлением с клавиатуры.

## Установка

```bash
pip install -r requirements.txt
```

Зависимости: `pygame>=2.0.0`.

## Использование

```bash
python main.py                          # GUI режим
python main.py --headless               # Консольный режим
python main.py --asm program.asm        # Загрузить и выполнить ассемблер
python main.py --binary boot.bin        # Загрузить бинарник
python main.py --headless --basic prog.bas  # Запустить BASIC
```

### Управление в GUI

| Клавиша | Действие |
|---------|----------|
| F1 | Сброс VM |
| F2 | Пауза/продолжить |
| F3 | Шаг (одна инструкция) |
| F5 | Ускорить CPU |
| F6 | Замедлить CPU |
| F11 | Полный экран |
| F12 | Скриншот |

## Структура проекта

```
PyVM/
├── main.py                  # Точка входа
├── requirements.txt
├── README.md
├── CHANGELOG.md
├── .gitignore
├── LICENSE
├── src/
│   ├── core/                # Ядро: CPU, Memory, Bus, Opcodes
│   ├── devices/             # Устройства: VGA, Keyboard, BIOS, Sound
│   ├── software/            # Софт: Assembler, BASIC, Compiler
│   └── utils/               # Утилиты: Debugger, Logger, Config
├── gui/                     # Интерфейс: MainWindow, панели, темы
└── programs/
    ├── tests/               # Тесты (cpu_test.asm)
    └── examples/            # Примеры (hello.asm)
```

## Тестирование

```bash
python -c "
import sys; sys.path.insert(0, '.')
from src.software.assembler import assemble
from src.core.bus import Bus
from src.core.cpu import CPU

code = assemble(open('programs/tests/cpu_test.asm').read())
bus = Bus(); cpu = CPU(bus); bus.bios.install(cpu)
bus.memory.load(code, 0x7C00)
cpu.set_seg('CS', 0x0000); cpu.ip = 0x7C00
for _ in range(100):
    if cpu.halted: break
    cpu.step()
assert cpu._reg16['AX'] == 0x68AC and cpu._reg16['BX'] == 0x0001
print('All tests passed')
"
```

## Лицензия

MIT. См. `LICENSE`.
