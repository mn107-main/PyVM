import re
import math
import random


class BASICInterpreter:
    def __init__(self):
        self.lines = {}
        self.variables = {}
        self.arrays = {}
        self.data = []
        self.data_index = 0
        self.current_line = 0
        self.running = False
        self.output = []

    def load(self, source):
        self.lines = {}
        self.variables = {}
        self.arrays = {}
        self.data = []
        self.data_index = 0
        self.output = []
        for line in source.split('\n'):
            line = line.strip()
            if not line:
                continue
            m = re.match(r'^(\d+)\s+(.*)', line)
            if m:
                num = int(m.group(1))
                code = m.group(2).strip()
                self.lines[num] = code
                if code.upper().startswith('DATA '):
                    items = code[5:].strip()
                    for item in items.split(','):
                        item = item.strip()
                        try:
                            self.data.append(int(item))
                        except ValueError:
                            try:
                                self.data.append(float(item))
                            except ValueError:
                                self.data.append(item)

    def run(self):
        self.running = True
        self.current_line = min(self.lines.keys()) if self.lines else 0
        line_numbers = sorted(self.lines.keys())
        max_line = max(line_numbers) if line_numbers else 0
        visited = set()
        while self.running:
            if self.current_line > max_line:
                break
            if self.current_line in self.lines:
                if self.current_line in visited:
                    break
                visited.add(self.current_line)
                prev_line = self.current_line
                self.execute_line(self.lines[self.current_line])
                if self.current_line == prev_line:
                    idx = line_numbers.index(self.current_line) if self.current_line in line_numbers else -1
                    if idx >= 0 and idx + 1 < len(line_numbers):
                        self.current_line = line_numbers[idx + 1]
                    else:
                        break
            else:
                break
        self.running = False
        return '\n'.join(self.output)

    def execute_line(self, code):
        code = code.strip()
        if not code:
            return
        parts = code.split(':', 1)
        if len(parts) > 1 and parts[0].isdigit():
            code = parts[1]
        stmt = code.split()[0].upper() if code.split() else ''
        if stmt == 'REM' or stmt == "'":
            return
        if '=' in code and not code.strip().upper().startswith(('IF ', 'FOR ', 'WHILE ', 'DATA ')):
            self._exec_let(code.strip())
            return
        if stmt == 'PRINT':
            self._exec_print(code[5:].strip())
        elif stmt == 'INPUT':
            self._exec_input(code[5:].strip())
        elif stmt == 'LET':
            self._exec_let(code[3:].strip())
        elif stmt == 'IF':
            self._exec_if(code[2:].strip())
        elif stmt == 'FOR':
            self._exec_for(code[3:].strip())
        elif stmt == 'NEXT':
            self._exec_next(code[4:].strip())
        elif stmt == 'GOTO':
            num = int(code[4:].strip())
            self.current_line = num
        elif stmt == 'GOSUB':
            num = int(code[5:].strip())
            self._gosub(num)
        elif stmt == 'RETURN':
            self._return()
        elif stmt in ('END', 'STOP'):
            self.running = False
        elif stmt == 'DATA':
            pass
        elif stmt == 'READ':
            self._exec_read(code[4:].strip())
        elif stmt == 'RESTORE':
            self.data_index = 0
        elif stmt == 'DIM':
            self._exec_dim(code[3:].strip())
        elif stmt == 'CLS':
            self.output.append('\n' * 50)
        elif stmt == 'POKE':
            self._exec_poke(code[4:].strip())
        elif stmt == 'PEEK':
            self._exec_peek(code[4:].strip())
        elif stmt == 'OUT':
            self._exec_out(code[3:].strip())
        elif stmt == 'WAIT':
            pass
        elif stmt == 'SOUND':
            self._exec_sound(code[5:].strip())
        elif stmt == 'BEEP':
            pass
        elif stmt == 'LOCATE':
            m = re.match(r'(\d+)\s*[,;]\s*(\d+)', code[6:].strip())
            if m:
                pass
        elif stmt == 'COLOR':
            pass
        elif stmt == 'SCREEN':
            m = re.match(r'(\d+)', code[6:].strip())
            if m:
                pass

    def _eval_expr(self, expr):
        expr = expr.strip()
        return self._eval_binary(expr)

    def _eval_binary(self, expr):
        expr = expr.strip()
        for op in ['+', '-', '*', '/']:
            if op in expr:
                idx = expr.index(op)
                left = expr[:idx].strip()
                right = expr[idx + 1:].strip()
                lv = self._eval_atom(left)
                rv = self._eval_atom(right)
                if op == '+': return lv + rv
                if op == '-': return lv - rv
                if op == '*': return lv * rv
                if op == '/': return lv // rv if isinstance(lv, int) and isinstance(rv, int) else lv / rv
        return self._eval_atom(expr)

    def _eval_atom(self, expr):
        expr = expr.strip()
        if expr.upper() == 'RND':
            return random.random()
        if expr.upper().startswith('RND('):
            val = self._eval_expr(expr[4:].rstrip(')'))
            if val <= 0:
                return random.random()
            return int(random.random() * val) + 1
        if expr.upper().startswith('INT('):
            inner = self._eval_expr(expr[4:].rstrip(')'))
            return int(inner)
        if expr.upper().startswith('ABS('):
            inner = self._eval_expr(expr[4:].rstrip(')'))
            return abs(inner)
        if expr.upper().startswith('SGN('):
            inner = self._eval_expr(expr[4:].rstrip(')'))
            return 1 if inner > 0 else (-1 if inner < 0 else 0)
        if expr.upper().startswith('SQR('):
            inner = self._eval_expr(expr[4:].rstrip(')'))
            return math.sqrt(inner)
        if expr.upper().startswith('LEN('):
            inner = expr[4:].rstrip(')').strip()
            if inner.startswith('"') and inner.endswith('"'):
                return len(inner) - 2
            return 0
        if expr.upper().startswith('VAL('):
            return 0
        if expr.upper().startswith('ASC('):
            return 0
        if expr.upper().startswith('CHR$('):
            return ''
        if expr.upper().startswith('LEFT$('):
            return ''
        if expr.upper().startswith('RIGHT$('):
            return ''
        if expr.upper().startswith('MID$('):
            return ''
        if expr.upper().startswith('STR$('):
            return ''
        if expr.startswith('"') or expr.startswith("'"):
            end = expr[1:].index(expr[0]) + 2
            return expr[1:end - 1]
        try:
            return int(expr)
        except ValueError:
            try:
                return float(expr)
            except ValueError:
                if expr in self.variables:
                    return self.variables[expr]
                if '(' in expr and expr.rstrip(')').isalpha():
                    varname = expr.split('(')[0].upper()
                    idx_str = expr[expr.index('(') + 1:expr.rindex(')')]
                    idx = int(self._eval_expr(idx_str))
                    if varname in self.arrays:
                        return self.arrays[varname][idx]
                return 0

    def _exec_print(self, arg):
        if not arg:
            self.output.append('')
            return
        parts = re.split(r'([;,])', arg)
        line = ''
        for p in parts:
            p = p.strip()
            if p == ';':
                pass
            elif p == ',':
                line += '\t'
            elif p.startswith('"') and p.endswith('"'):
                line += p[1:-1]
            else:
                val = self._eval_expr(p)
                line += str(val)
        self.output.append(line)

    def _exec_input(self, arg):
        prompt = ''
        if ';' in arg:
            prompt_part, var = arg.split(';', 1)
            prompt = prompt_part.strip().strip('"').strip("'")
            var = var.strip()
        else:
            var = arg.strip()
        if prompt:
            self.output.append(prompt + ' ')
        self.output.append('? ')
        if var in self.variables:
            pass
        else:
            self.variables[var] = 0

    def _exec_let(self, arg):
        m = re.match(r'(\w[\w\$\%\!]*)\s*=\s*(.*)', arg)
        if m:
            varname = m.group(1).upper()
            expr = m.group(2).strip()
            val = self._eval_expr(expr)
            self.variables[varname] = val

    def _exec_if(self, arg):
        m = re.match(r'(.+?)\s+THEN\s+(.+)', arg, re.IGNORECASE)
        if m:
            cond = m.group(1).strip()
            then_part = m.group(2).strip()
            if self._eval_cond(cond):
                if then_part.isdigit():
                    self.current_line = int(then_part)
                else:
                    self.execute_line(then_part)

    def _eval_cond(self, cond):
        ops = [('>=', lambda a, b: a >= b), ('<=', lambda a, b: a <= b),
               ('<>', lambda a, b: a != b), ('>', lambda a, b: a > b),
               ('<', lambda a, b: a < b), ('=', lambda a, b: a == b)]
        for op, func in ops:
            if op in cond:
                left, right = cond.split(op, 1)
                lv = self._eval_expr(left.strip())
                rv = self._eval_expr(right.strip())
                return func(lv, rv)
        return bool(self._eval_expr(cond))

    def _exec_for(self, arg):
        m = re.match(r'(\w+)\s*=\s*(\S+)\s+TO\s+(\S+)(?:\s+STEP\s+(\S+))?', arg, re.IGNORECASE)
        if m:
            varname = m.group(1).upper()
            start = self._eval_expr(m.group(2))
            end = self._eval_expr(m.group(3))
            step = self._eval_expr(m.group(4)) if m.group(4) else 1
            loop = {
                'var': varname,
                'start': start,
                'end': end,
                'step': step,
                'line': self.current_line,
            }
            if not hasattr(self, '_for_stack'):
                self._for_stack = []
            self._for_stack.append(loop)
            self.variables[varname] = start

    def _exec_next(self, arg):
        if hasattr(self, '_for_stack') and self._for_stack:
            loop = self._for_stack[-1]
            varname = arg.strip().upper() if arg.strip() else loop['var']
            self.variables[varname] = self.variables.get(varname, 0) + loop['step']
            if (loop['step'] >= 0 and self.variables[varname] <= loop['end']) or \
               (loop['step'] < 0 and self.variables[varname] >= loop['end']):
                self.current_line = loop['line']
            else:
                self._for_stack.pop()

    def _exec_gosub(self, line_num):
        if not hasattr(self, '_return_stack'):
            self._return_stack = []
        self._return_stack.append(self.current_line)
        self.current_line = line_num

    def _return(self):
        if hasattr(self, '_return_stack') and self._return_stack:
            self.current_line = self._return_stack.pop()

    def _exec_read(self, arg):
        vars_list = [v.strip() for v in arg.split(',')]
        for var in vars_list:
            if self.data_index < len(self.data):
                self.variables[var.upper()] = self.data[self.data_index]
                self.data_index += 1

    def _exec_dim(self, arg):
        m = re.match(r'(\w+)\s*\((\d+)\)', arg)
        if m:
            varname = m.group(1).upper()
            size = int(m.group(2)) + 1
            self.arrays[varname] = [0] * size

    def _exec_poke(self, arg):
        m = re.match(r'(\S+)\s*[,;]\s*(\S+)', arg)
        if m:
            addr = self._eval_expr(m.group(1))
            value = self._eval_expr(m.group(2))
            pass

    def _exec_peek(self, arg):
        pass

    def _exec_out(self, arg):
        m = re.match(r'(\S+)\s*[,;]\s*(\S+)', arg)
        if m:
            port = self._eval_expr(m.group(1))
            value = self._eval_expr(m.group(2))
            pass

    def _exec_sound(self, arg):
        m = re.match(r'(\S+)\s*[,;]\s*(\S+)', arg)
        if m:
            freq = self._eval_expr(m.group(1))
            duration = self._eval_expr(m.group(2))
            pass
