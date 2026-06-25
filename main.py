#!/usr/bin/env python3
"""PyVM - Virtual Machine entry point."""

import sys
import os


def main():
    sys.path.insert(0, os.path.dirname(__file__))

    import argparse
    parser = argparse.ArgumentParser(description='PyVM - Virtual Machine')
    parser.add_argument('--binary', '-b', type=str, help='Load binary file')
    parser.add_argument('--asm', '-a', type=str, help='Load assembly source file')
    parser.add_argument('--basic', type=str, help='Load BASIC source file')
    parser.add_argument('--debug', '-d', action='store_true', help='Enable debug mode')
    parser.add_argument('--speed', '-s', type=int, default=1000, help='CPU speed (inst/s)')
    parser.add_argument('--no-gui', action='store_true', help='Run without GUI')
    parser.add_argument('--dump', type=str, help='Dump memory state to file')
    parser.add_argument('--headless', action='store_true', help='Headless mode (no pygame)')
    args = parser.parse_args()

    if args.headless or args.no_gui:
        run_headless(args)
    else:
        run_gui(args)


def run_gui(args):
    try:
        from gui.main_window import MainWindow
    except ImportError as e:
        print(f'Error loading GUI: {e}')
        print('Falling back to headless mode...')
        run_headless(args)
        return

    from src.utils.logger import Logger
    logger = Logger('PyVM', 'DEBUG' if args.debug else 'INFO')

    vm = MainWindow(width=1024, height=600, debug=args.debug)
    vm.cpu_speed = args.speed

    if args.binary:
        logger.info(f'Loading binary: {args.binary}')
        vm.load_program(args.binary)
    elif args.asm:
        logger.info(f'Loading assembly: {args.asm}')
        with open(args.asm, 'r') as f:
            source = f.read()
        vm.run_asm(source)

    logger.info('Starting VM...')
    try:
        vm.run()
    except KeyboardInterrupt:
        logger.info('VM stopped by user')
    except Exception as e:
        logger.error(f'VM error: {e}')
        import traceback
        traceback.print_exc()


def run_headless(args):
    sys.path.insert(0, os.path.dirname(__file__))
    from src.core.bus import Bus
    from src.core.cpu import CPU
    from src.utils.logger import Logger

    logger = Logger('PyVM', 'DEBUG' if args.debug else 'INFO')
    bus = Bus()
    cpu = CPU(bus)
    bus.bios.install(cpu)
    bus.boot()

    if args.binary:
        logger.info(f'Loading binary: {args.binary}')
        with open(args.binary, 'rb') as f:
            data = f.read()
        bus.memory.load(data, 0x7C00)
        cpu.set_seg('CS', 0x0000)
        cpu.ip = 0x7C00
    elif args.asm:
        from src.software.assembler import assemble
        logger.info(f'Loading assembly: {args.asm}')
        with open(args.asm, 'r') as f:
            source = f.read()
        code = assemble(source)
        bus.memory.load(code, 0x7C00)
        cpu.set_seg('CS', 0x0000)
        cpu.ip = 0x7C00
    elif args.basic:
        from src.software.basic import BASICInterpreter
        logger.info(f'Running BASIC: {args.basic}')
        with open(args.basic, 'r') as f:
            source = f.read()
        basic = BASICInterpreter()
        basic.load(source)
        result = basic.run()
        print(result)
        return

    logger.info(f'Starting CPU execution (IP={cpu.ip:04X} CS={cpu._seg["CS"]:04X})...')
    try:
        max_instructions = 100000
        for i in range(max_instructions):
            if cpu.halted:
                logger.info(f'CPU halted after {i} instructions')
                break
            cpu.step()
            if i % 10000 == 0:
                logger.debug(f'[{i}] {cpu}')
        else:
            logger.warn(f'Reached max instructions ({max_instructions})')
    except KeyboardInterrupt:
        logger.info('Execution interrupted')
    except Exception as e:
        logger.error(f'Execution error: {e}')
        import traceback
        traceback.print_exc()

    if args.dump:
        logger.info(f'Dumping memory to {args.dump}')
        with open(args.dump, 'wb') as f:
            f.write(bus.memory.snapshot())

    print(f'\\nFinal CPU state:')
    print(f'  {cpu}')
    print(f'  Instructions: {cpu.instruction_count}')


if __name__ == '__main__':
    main()
