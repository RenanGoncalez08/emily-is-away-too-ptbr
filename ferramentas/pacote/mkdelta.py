"""Gera um delta binario simples (estilo rsync) de ORIG -> NOVO.
Formato (.emdelta), tudo little-endian:
  magic 'EMD1' | u32 nOps | ops...
  op 0 COPY: u8 0 | u32 srcOffset | u32 len
  op 1 ADD : u8 1 | u32 len | bytes
O arquivo todo e gravado comprimido em gzip.
"""
import sys, struct, gzip, hashlib

B = 32  # tamanho do bloco de indice
MOD = 1 << 32
BASE = 257


def build_index(src):
    idx = {}
    for off in range(0, len(src) - B + 1, B):
        blk = src[off:off + B]
        idx.setdefault(blk, off)
    return idx


def diff(src, dst):
    idx = build_index(src)
    ops = []  # ('C', off, len) | ('A', bytes)
    pend = bytearray()
    i = 0
    n = len(dst)
    # busca por bloco exato em cada posicao (dict de bytes -> rapido o suficiente)
    while i < n:
        off = idx.get(dst[i:i + B]) if i + B <= n else None
        if off is None:
            pend.append(dst[i]); i += 1
            continue
        # estende para tras sobre o pendente
        s, d = off, i
        while s > 0 and pend and src[s - 1] == pend[-1]:
            s -= 1; d -= 1; pend.pop()
        # estende para frente
        e = off + B; j = i + B
        while e < len(src) and j < n and src[e] == dst[j]:
            e += 1; j += 1
        if pend:
            ops.append(('A', bytes(pend))); pend = bytearray()
        # funde com COPY anterior contiguo
        if ops and ops[-1][0] == 'C' and ops[-1][1] + ops[-1][2] == s:
            ops[-1] = ('C', ops[-1][1], ops[-1][2] + (e - s))
        else:
            ops.append(('C', s, e - s))
        i = j
    if pend:
        ops.append(('A', bytes(pend)))
    return ops


def encode(ops):
    out = bytearray(b'EMD1' + struct.pack('<I', len(ops)))
    for op in ops:
        if op[0] == 'C':
            out += struct.pack('<BII', 0, op[1], op[2])
        else:
            out += struct.pack('<BI', 1, len(op[1])) + op[1]
    return gzip.compress(bytes(out), 9)


def apply(src, delta):
    d = gzip.decompress(delta)
    assert d[:4] == b'EMD1'
    (nops,) = struct.unpack_from('<I', d, 4); p = 8
    out = bytearray()
    for _ in range(nops):
        t = d[p]; p += 1
        if t == 0:
            o, l = struct.unpack_from('<II', d, p); p += 8; out += src[o:o + l]
        else:
            (l,) = struct.unpack_from('<I', d, p); p += 4; out += d[p:p + l]; p += l
    return bytes(out)


if __name__ == '__main__':
    a, b, outp = sys.argv[1:4]
    src = open(a, 'rb').read(); dst = open(b, 'rb').read()
    ops = diff(src, dst)
    enc = encode(ops)
    assert apply(src, enc) == dst, 'delta nao reproduz o arquivo'
    open(outp, 'wb').write(enc)
    addb = sum(len(o[1]) for o in ops if o[0] == 'A')
    print(f'{outp}: {len(ops)} ops, {addb} bytes novos, delta {len(enc)} bytes')
