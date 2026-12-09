import re

K = "C:/Program Files/KiCad/10.0/share/kicad"


def block(text, start):
    depth = 0
    i = start
    in_str = False
    while True:
        c = text[i]
        if in_str:
            if c == chr(92):
                i += 1
            elif c == '"':
                in_str = False
        else:
            if c == '"':
                in_str = True
            elif c == '(':
                depth += 1
            elif c == ')':
                depth -= 1
                if depth == 0:
                    return text[start:i + 1]
        i += 1


def _symbol_block(lib, name):
    t = open(f"{K}/symbols/{lib}.kicad_sym", encoding="utf-8").read()
    m = re.search(r'\(symbol "%s"' % re.escape(name), t)
    if not m:
        raise SystemExit(f"Sembol bulunamadi: {lib}:{name}")
    return block(t, m.start())


def extends_chain(lib, name):
    """Base -> ... -> name sırasıyla sembol adlarını döndürür."""
    names = []
    cur = name
    seen = set()
    while cur and cur not in seen:
        seen.add(cur)
        names.append(cur)
        b = _symbol_block(lib, cur)
        ext = re.search(r'\(extends "([^"]+)"', b)
        cur = ext.group(1) if ext else None
    return list(reversed(names))


def pins(lib, name):
    chain = extends_chain(lib, name)
    b = _symbol_block(lib, chain[0])  # en temel sembol pinleri taşır
    out = []
    for p in re.finditer(
        r'\(pin \S+ \S+\s+\(at ([-\d.]+) ([-\d.]+) (\d+)\).*?'
        r'\(name "([^"]*)".*?\(number "([^"]+)"', b, re.S
    ):
        out.append((p.group(5), p.group(4), p.group(1), p.group(2), p.group(3)))
    return out


def lib_symbol_text(lib_id):
    lib, name = lib_id.split(":")
    body = _symbol_block(lib, name)
    return re.sub(
        r'\(symbol "%s"' % re.escape(name),
        f'(symbol "{lib}:{name}"', body, count=1
    )
