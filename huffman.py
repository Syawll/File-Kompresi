
def number_to_bytes(number, size):
    if number >= 256 ** size:
        raise ValueError("Angka terlalu besar untuk " + str(size) + " byte")
    result = bytearray()
    for _ in range(size):
        result.insert(0, number % 256)
        number = number // 256
    return result

def bytes_to_number(data, start, size):
    number = 0
    for i in range(start, start + size):
        number = number * 256 + data[i]
    return number

def build_tree(freq):
    nodes = []
    counter = 0
    for symbol in sorted(freq):
        nodes.append((freq[symbol], counter, symbol))
        counter += 1

    while len(nodes) > 1:
        nodes.sort()
        f1, _, left = nodes.pop(0)
        f2, _, right = nodes.pop(0)
        nodes.append((f1 + f2, counter, (left, right)))
        counter += 1

    return nodes[0][2]

def build_codes(node, prefix, codes):
    if type(node) == int:
        if prefix == "":
            prefix = "0"
        codes[node] = prefix
    else:
        build_codes(node[0], prefix + "0", codes)
        build_codes(node[1], prefix + "1", codes)

def compress(data):
    if len(data) == 0:
        return b""

    freq = {}
    for byte in data:
        if byte in freq:
            freq[byte] += 1
        else:
            freq[byte] = 1

    tree = build_tree(freq)
    codes = {}
    build_codes(tree, "", codes)

    out = bytearray()
    out += number_to_bytes(len(data), 4)
    out += number_to_bytes(len(freq), 2)
    for symbol in sorted(freq):
        out.append(symbol)
        out += number_to_bytes(freq[symbol], 4)

    bits = ""
    for byte in data:
        bits += codes[byte]
    while len(bits) % 8 != 0:
        bits += "0"

    for i in range(0, len(bits), 8):
        value = 0
        for j in range(i, i + 8):
            value = value * 2
            if bits[j] == "1":
                value = value + 1
        out.append(value)

    return bytes(out)

def decompress(data):
    if len(data) == 0:
        return b""

    length = bytes_to_number(data, 0, 4)
    n_symbols = bytes_to_number(data, 4, 2)
    pos = 6
    freq = {}
    for _ in range(n_symbols):
        symbol = data[pos]
        freq[symbol] = bytes_to_number(data, pos + 1, 4)
        pos += 5

    tree = build_tree(freq)

    if type(tree) == int:
        result = bytearray()
        for _ in range(length):
            result.append(tree)
        return bytes(result)

    bits = ""
    for i in range(pos, len(data)):
        number = data[i]
        chunk = ""
        for _ in range(8):
            chunk = str(number % 2) + chunk
            number = number // 2
        bits += chunk

    result = bytearray()
    node = tree
    for bit in bits:
        if bit == "0":
            node = node[0]
        else:
            node = node[1]
        if type(node) == int:
            result.append(node)
            node = tree
            if len(result) == length:
                break
    return bytes(result)
