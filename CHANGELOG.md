# Changelog

## v1.0.0 (2026-06-25)

Первая стабильная версия PyVM — 16-bit виртуальной машины.

### Core
- CPU: 16-bit регистры (AX, BX, CX, DX, SP, BP, SI, DI), 8-bit субрегистры (AL–DH)
- Сегментные регистры: CS, DS, ES, SS
- Флаги: CF, PF, AF, ZF, SF, IF, DF, OF
- Реализовано 80+ инструкций: MOV, ADD, SUB, CMP, AND, OR, XOR, INC, DEC, PUSH, POP, JMP, CALL, RET, RETF, conditional jumps, LOOP/LOOPE/LOOPNE/JCXZ, INT/IRET, IN/OUT, NOP/HLT, CLC/STC/CLI/STI/CLD/STD/CMC, XCHG, TEST
- ModRM-декодирование для всех режимов адресации (регистр-регистр, регистр-память, immediate)
- Память: 1088KB (0x110000) с сегментной адресацией
- Bus: связь CPU с памятью и устройствами через общую шину

### Devices
- VGA: текстовый режим 80×25 (8×16 bitmap font), графический режим 320×200
- Keyboard: PS/2 с 84 сканкодами, Shift/Ctrl/Alt/CapsLock, 32-байтным кольцевым буфером
- BIOS: обработчики INT 0x10, 0x13, 0x15, 0x16, 0x19, 0x1A, 0x20, 0x21; портовый I/O
- Sound: 3-канальный, 4 waveform, 44.1 кГц, PCM output

### Software
- Assembler: двухпроходный, ~40 мнемоник, DB/DW/ORG, label resolution
- BASIC: PRINT, INPUT, LET, IF/THEN/ELSE, FOR/NEXT, GOTO, GOSUB/RETURN, DATA/READ, DIM, арифметические выражения, RND/INT/ABS/SGN/SQR
- Compiler: обёртка над ассемблером

### Utils
- Debugger: брейкпоинты, watchpoints, дизассемблер, дамп памяти, стек, состояние CPU
- Logger: DEBUG/INFO/WARN/ERROR, файловый вывод
- Config: JSON-конфигурация с дефолтами (CPU speed, VGA scale, sound, theme)

### GUI
- Pygame-окно с VGA-экраном (scale 2x), панелью отладки, терминалом, статусбаром
- Управление: F1-сброс, F2-пауза, F3-шаг, F5/F6-скорость, F11-полный экран, F12-скриншот
- Темы: Dark (по умолчанию) и Light с полной цветовой схемой

### Programs
- `cpu_test.asm`: тест всех базовых инструкций (ADD, SUB, AND, OR, XOR, PUSH/POP, INC/DEC)
- `hello.asm`: вывод текста через INT 0x10

### Исправлено
- Направление ModRM-декодирования для MOV/ADD/SUB/CMP/AND/OR/XOR (0x89/0x8B, 0x01/0x03 и т.д.)
- Порядок вычисления IP при относительных прыжках (fetch до вычисления IP)
- Тип возвращаемого значения из Keyboard._enqueue (str → int)
- Парсинг арифметических выражений в BASIC (добавлен _eval_binary)
