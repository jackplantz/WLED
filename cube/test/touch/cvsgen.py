#!/usr/bin/env python3
# Tiny infix -> .cvs compiler used to write the touch effects readably (the generated .cvs files are the real sources
# the assembler uses; they are checked in next to the .src files).  Usage: python3 cvsgen.py in.src out.cvs
#
# Source syntax (line based, '//' comments):
#   @name Lightning / @color #.. / @icon M.. / @knobs a,b,c,d / @desc text   metadata, copied as directives
#   @touch                      touch-layer flag
#   frame: / pixel:             sections
#   local a b c                 names for locals l0.. (max 16 per section, allocated in order)
#   const NAME 3.5              compile time constant
#   a = expr                    store local;   G[expr] = expr   store global (literal index -> STG)
#   if expr goto L / ifnot expr goto L / goto L / L:
#   out(r,g,b)
# Expressions: + - * / % < <= > >= == != && || ! unary -, numbers, locals, consts, $input (IN), T(slot).field (TCH),
#   G[expr], and functions abs min max floor fract sat pow sqrt sin cos tri wave hash mix smooth gdist onface dist3 rand.
import re, sys

FUN = {'mod': 'mod', 'abs': 'abs', 'min': 'min', 'max': 'max', 'floor': 'floor', 'fract': 'fract', 'sat': 'sat', 'pow': 'pow',
       'sqrt': 'sqrt', 'sin': 'sin', 'cos': 'cos', 'tri': 'tri', 'wave': 'wave', 'hash': 'hash', 'mix': 'mix',
       'smooth': 'smooth', 'gdist': 'gdist', 'onface': 'onface', 'dist3': 'dist3', 'rand': 'rand', 'noise3': 'noise3'}
BIN = [('||', 'or')], [('&&', 'and')], [('==', 'eq'), ('!=', 'ne')], [('<=', 'le'), ('>=', 'ge'), ('<', 'lt'), ('>', 'gt')], \
      [('+', 'add'), ('-', 'sub')], [('*', 'mul'), ('/', 'div'), ('%', 'mod')]
TOK = re.compile(r'\s*(\d+\.?\d*(?:[eE][-+]?\d+)?|\.\d+|[A-Za-z_$][A-Za-z_0-9]*|\|\||&&|==|!=|<=|>=|[-+*/%<>!(),.\[\]])')

class Comp:
    def __init__(self): self.consts = {}; self.locs = {}; self.out = []
    def tokens(self, s):
        pos, t = 0, []
        s = s.strip()
        while pos < len(s):
            m = TOK.match(s, pos)
            if not m: raise SyntaxError('bad token at %r' % s[pos:])
            t.append(m.group(1)); pos = m.end()
            while pos < len(s) and s[pos] == ' ': pos += 1
        return t
    def expr(self, s):
        self.t = self.tokens(s); self.p = 0
        r = self.parse(0)
        if self.p != len(self.t): raise SyntaxError('trailing tokens in %r' % s)
        return r
    def peek(self): return self.t[self.p] if self.p < len(self.t) else None
    def take(self, x=None):
        v = self.peek()
        if x is not None and v != x: raise SyntaxError('expected %s got %s in %s' % (x, v, self.t))
        self.p += 1; return v
    # an expression result is a list of ops; ('num', v) alone is constant-foldable
    def parse(self, lvl):
        if lvl == len(BIN): return self.unary()
        a = self.parse(lvl + 1)
        while self.peek() in [o for o, _ in BIN[lvl]]:
            tok = self.take(); op = dict(BIN[lvl])[tok]
            b = self.parse(lvl + 1)
            if len(a) == 1 and len(b) == 1 and a[0][0] == 'num' and b[0][0] == 'num' and op in ('add', 'sub', 'mul', 'div'):
                x, y = a[0][1], b[0][1]
                a = [('num', {'add': x + y, 'sub': x - y, 'mul': x * y, 'div': x / y if y else 0}[op])]
            else: a = a + b + [(op,)]
        return a
    def unary(self):
        v = self.peek()
        if v == '-':
            self.take(); a = self.unary()
            return [('num', -a[0][1])] if len(a) == 1 and a[0][0] == 'num' else a + [('neg',)]
        if v == '!': self.take(); return self.unary() + [('not',)]
        return self.primary()
    def primary(self):
        v = self.take()
        if v == '(':
            a = self.parse(0); self.take(')'); return a
        if re.match(r'\d|\.\d', v): return [('num', float(v))]
        if v == '$': raise SyntaxError('$')
        if v.startswith('$'): return [('in', v[1:])]
        if v == 'T':
            self.take('('); a = self.parse(0); self.take(')'); self.take('.'); f = self.take()
            return a + [('tch', f)]
        if v == 'G':
            self.take('['); a = self.parse(0); self.take(']')
            if len(a) == 1 and a[0][0] == 'num': return [('ldg', int(a[0][1]))]
            return a + [('ldgi',)]
        if v in FUN:
            self.take('('); args = []
            if self.peek() != ')':
                args.append(self.parse(0))
                while self.peek() == ',': self.take(); args.append(self.parse(0))
            self.take(')')
            return [o for a in args for o in a] + [(FUN[v],)]
        if v in self.consts: return [('num', self.consts[v])]
        if v in self.locs: return [('ldl', self.locs[v])]
        raise SyntaxError('unknown name %r' % v)
    def emit(self, ops, ind='  '):
        for o in ops:
            if o[0] == 'num': self.out.append('%s%s' % (ind, repr(float(o[1]))))
            elif len(o) == 1: self.out.append(ind + o[0])
            else: self.out.append('%s%s %s' % (ind, o[0], o[1]))

def compile_src(text):
    c = Comp(); head = []
    for raw in text.splitlines():
        line = raw.split('//')[0].strip()
        if not line: continue
        if line.startswith('@'):
            k, _, v = line[1:].partition(' ')
            if k == 'touch': head.append('touch')
            elif k == 'icon': head.append('icon ' + v)
            else: head.append('%s %s' % (k, v))
            continue
        if line in ('frame:', 'pixel:'):
            c.out.append(line); c.locs = {}; continue
        if line.startswith('local '):
            for n in line.split()[1:]:
                if len(c.locs) >= 16: raise SyntaxError('more than 16 locals')
                c.locs[n] = len(c.locs)
            continue
        if line.startswith('alias '):
            _, n, o = line.split(); c.locs[n] = c.locs[o]; continue
        if line.startswith('const '):
            _, n, v = line.split(None, 2); c.consts[n] = c.expr(v)[0][1]; continue
        m = re.match(r'^(if|ifnot)\s+(.*)\s+goto\s+(\w+)$', line)
        if m:
            c.emit(c.expr(m.group(2)))
            if m.group(1) == 'if': c.out.append('  not')
            c.out.append('  jz ' + m.group(3)); continue
        m = re.match(r'^goto\s+(\w+)$', line)
        if m: c.out.append('  jmp ' + m.group(1)); continue
        m = re.match(r'^(\w+):$', line)
        if m: c.out.append(m.group(1) + ':'); continue
        m = re.match(r'^out\((.*)\)$', line)
        if m:
            # split top-level commas
            parts, d, cur = [], 0, ''
            for ch in m.group(1):
                if ch == '(' : d += 1
                if ch == ')' : d -= 1
                if ch == ',' and d == 0: parts.append(cur); cur = ''
                else: cur += ch
            parts.append(cur)
            for p in parts: c.emit(c.expr(p))
            c.out.append('  out_rgb'); continue
        m = re.match(r'^G\[(.*)\]\s*=\s*(.*)$', line)
        if m:
            idx = c.expr(m.group(1))
            if len(idx) == 1 and idx[0][0] == 'num':
                c.emit(c.expr(m.group(2))); c.out.append('  stg %d' % int(idx[0][1]))
            else:
                c.emit(idx); c.emit(c.expr(m.group(2))); c.out.append('  stgi')
            continue
        m = re.match(r'^(\w+)\s*=\s*(.*)$', line)
        if m and m.group(1) in c.locs:
            c.emit(c.expr(m.group(2))); c.out.append('  stl %d' % c.locs[m.group(1)]); continue
        raise SyntaxError('cannot parse: ' + raw)
    return '\n'.join(head + c.out) + '\n'

if __name__ == '__main__':
    src = open(sys.argv[1]).read()
    open(sys.argv[2], 'w').write('; GENERATED from %s by cube/test/touch/cvsgen.py. Edit the .src, not this file.\n' % sys.argv[1].split('/')[-1] + compile_src(src))
