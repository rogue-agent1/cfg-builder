#!/usr/bin/env python3
"""Control Flow Graph Builder - Build and visualize CFGs from basic blocks."""
import sys, re

def build_cfg(text):
    blocks = {}; edges = []; current = "entry"; blocks[current] = []; order = ["entry"]
    for line in text.strip().split("\n"):
        line = line.strip()
        if not line or line.startswith("#"): continue
        if line.endswith(":"):
            current = line[:-1]
            if current not in blocks: blocks[current] = []; order.append(current)
        else:
            blocks[current].append(line)
    for i, label in enumerate(order):
        instrs = blocks[label]
        has_jump = False
        for instr in instrs:
            m = re.search(r"goto\s+(\w+)", instr)
            if m: edges.append((label, m.group(1))); has_jump = True
            m = re.match(r"if\s+.*\s+goto\s+(\w+)", instr)
            if m:
                if i + 1 < len(order):
                    edges.append((label, order[i + 1]))
        if not has_jump and not any("return" in i for i in instrs):
            if i + 1 < len(order):
                edges.append((label, order[i + 1]))
    return blocks, edges, order

def dominators(blocks, edges, order):
    preds = {b: set() for b in order}
    for src, dst in edges:
        preds[dst].add(src)
    dom = {b: set(order) for b in order}
    dom[order[0]] = {order[0]}
    changed = True
    while changed:
        changed = False
        for b in order[1:]:
            new = set(order)
            for p in preds[b]:
                new &= dom[p]
            new.add(b)
            if new != dom[b]: dom[b] = new; changed = True
    return dom

def main():
    if len(sys.argv) < 2:
        print("Usage: cfg_build.py <file>"); sys.exit(1)
    with open(sys.argv[1]) as f:
        text = f.read()
    blocks, edges, order = build_cfg(text)
    print(f"=== Control Flow Graph ({len(blocks)} blocks, {len(edges)} edges) ===\n")
    for label in order:
        print(f"  [{label}] ({len(blocks[label])} instrs)")
    print("\nEdges:")
    for src, dst in edges:
        print(f"  {src} -> {dst}")
    dom = dominators(blocks, edges, order)
    print("\nDominators:")
    for b in order:
        print(f"  dom({b}) = {{{', '.join(sorted(dom[b]))}}}")
    # DOT output
    print("\n=== DOT Graph ===")
    print("digraph CFG {")
    for src, dst in edges:
        print(f'  "{src}" -> "{dst}";')
    print("}")

if __name__ == "__main__":
    main()
