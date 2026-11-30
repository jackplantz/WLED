#!/usr/bin/env python3
# Static worst case of ops in the pixel section of a .cvs with the usual touch loop (label "loop:", body ends with "jmp loop"),
# assuming the loop runs N times (the scripts draw at most 4 touches). Usage: maxops.py file.cvs [N=4]
import sys
n = int(sys.argv[2]) if len(sys.argv) > 2 else 4
lines = [l.split(';')[0].strip() for l in open(sys.argv[1])]
i = lines.index('pixel:'); code = [l for l in lines[i + 1:] if l]
ins, labels = [], {}
for l in code:
    if l.endswith(':'): labels[l[:-1]] = len(ins)
    else: ins.append(l.split())
sys.setrecursionlimit(10000)
memo = {}
def longest(pc, stop):          # longest op count from pc until END/jmp to loop (counted) -> returns (ops, hitloop)
    if pc in memo: return memo[pc]
    if pc >= len(ins): return 0
    op = ins[pc]
    if op[0] == 'jmp' and op[1] == 'loop': r = 1
    elif op[0] == 'jmp': r = 1 + longest(labels[op[1]], stop)
    elif op[0] == 'jz': r = 1 + max(longest(pc + 1, stop), longest(labels[op[1]], stop))
    else: r = 1 + longest(pc + 1, stop)
    memo[pc] = r; return r
loop = labels['loop']
body = longest(loop, None)                      # one iteration from the loop test: includes the exit test path
# exit path: from loop head to 'done'
done = longest(labels['done'], None)
head = loop                                      # ops before loop
# iteration that exits: loop test only (ifnot ... jz done) -> cost of ops until jz done plus done section
exit_cost = 0; pc = loop
while ins[pc][0] != 'jz': pc += 1
exit_cost = pc - loop + 1 + done
print('ops before loop %d, worst iteration %d, exit %d  ->  worst total for N=%d: %d' % (head, body, exit_cost, n, head + n * body + exit_cost))
