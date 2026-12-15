"""A second source for the 8b/10b code, for the tests of parcel D.

The 5b/6b and 3b/4b tables (one column for each running disparity, each written out in full, not derived from the
other column) and the disparity rule, written by the parcel's first writer from its own knowledge of the published
tables: no file of the tree is a publication they were read from, and the same writer wrote the modules, so a slip
of that knowledge can be in both (rtl/README.md, "The tests" and "What nothing checks"). It does not read the gate's
authority.json, its table8b10b.py or the table file; the gate's table is the arbiter.

A code word is an int with bit 0 the first bit sent ("a"), as the modules' ports have it.
"""

# 5b/6b: x -> (word at RD-, word at RD+), strings abcdei, a first
D6 = [
    ("100111", "011000"), ("011101", "100010"), ("101101", "010010"), ("110001", "110001"),
    ("110101", "001010"), ("101001", "101001"), ("011001", "011001"), ("111000", "000111"),
    ("111001", "000110"), ("100101", "100101"), ("010101", "010101"), ("110100", "110100"),
    ("001101", "001101"), ("101100", "101100"), ("011100", "011100"), ("010111", "101000"),
    ("011011", "100100"), ("100011", "100011"), ("010011", "010011"), ("110010", "110010"),
    ("001011", "001011"), ("101010", "101010"), ("011010", "011010"), ("111010", "000101"),
    ("110011", "001100"), ("100110", "100110"), ("010110", "010110"), ("110110", "001001"),
    ("001110", "001110"), ("101110", "010001"), ("011110", "100001"), ("101011", "010100"),
]
K28_6 = ("001111", "110000")

# 3b/4b: y -> (word at RD-, word at RD+), strings fghj, f first
D4 = [("1011", "0100"), ("1001", "1001"), ("0101", "0101"), ("1100", "0011"),
      ("1101", "0010"), ("1010", "1010"), ("0110", "0110"), ("1110", "0001")]
A7 = ("0111", "1000")
K4 = [("1011", "0100"), ("0110", "1001"), ("1010", "0101"), ("1100", "0011"),
      ("1101", "0010"), ("0101", "1010"), ("1001", "0110"), ("0111", "1000")]

CONTROL_BYTES = [0x1C, 0x3C, 0x5C, 0x7C, 0x9C, 0xBC, 0xDC, 0xFC, 0xF7, 0xFB, 0xFD, 0xFE]


def ones(s):
    return s.count("1")


def encode(byte, k, rd):
    """-> (word, rd_next, k_err). word and rd_next are None when k_err."""
    x, y = byte & 31, byte >> 5
    if k and byte not in CONTROL_BYTES:
        return None, None, True
    s6 = (K28_6 if (k and x == 28) else D6[x])[rd]
    rd1 = rd ^ (0 if ones(s6) == 3 else 1)
    if k:
        s4 = K4[y][rd1]
    elif y == 7 and ((rd1 == 0 and x in (17, 18, 20)) or (rd1 == 1 and x in (11, 13, 14))):
        s4 = A7[rd1]
    else:
        s4 = D4[y][rd1]
    rd2 = rd1 ^ (0 if ones(s4) == 2 else 1)
    return to_int(s6 + s4), rd2, False


def encode_kerr(byte, rd):
    """The encoder's value when k is 1 and byte is not a control symbol (k_err 1), as rtl/README.md states it: the
    data symbol's 5b/6b group at rd, then the control column's 3b/4b group of y at the disparity after the 6b group.
    -> (word, rd_next). A choice of the module's, not the standard's."""
    x, y = byte & 31, byte >> 5
    assert byte not in CONTROL_BYTES
    s6 = D6[x][rd]
    rd1 = rd ^ (0 if ones(s6) == 3 else 1)
    s4 = K4[y][rd1]
    rd2 = rd1 ^ (0 if ones(s4) == 2 else 1)
    return to_int(s6 + s4), rd2


def to_int(s):
    return sum(1 << i for i, ch in enumerate(s) if ch == "1")


def to_str(w, n=10):
    return "".join("1" if (w >> i) & 1 else "0" for i in range(n))


def _build():
    tab = ({}, {})
    for k, byte in [(0, b) for b in range(256)] + [(1, b) for b in CONTROL_BYTES]:
        for rd in (0, 1):
            w, rdn, err = encode(byte, k, rd)
            assert not err
            assert w not in tab[rd], "two symbols with one word"
            tab[rd][w] = (byte, k, rdn)
    return tab


TAB = _build()


def decode(word, rd):
    """-> (data, k, code_err, disp_err, rd_next); data, k, rd_next are None where the module's value is not judged."""
    here, other = TAB[rd], TAB[1 - rd]
    if word in here:
        d, k, rn = here[word]
        return d, k, False, False, rn
    if word in other:
        d, k, rn = other[word]
        return d, k, False, True, None
    return None, None, True, False, None


def symbols():
    return [(b, 0) for b in range(256)] + [(b, 1) for b in CONTROL_BYTES]


if __name__ == "__main__":
    n = sum(len(t) for t in TAB)
    print("symbols", len(symbols()), "words (both columns)", n)
