
WINDOW = 4095
MAX_LEN = 255

def compress(data):
    result = bytearray()
    n = len(data)
    i = 0
    while i < n:
        best_len = 0
        best_off = 0

        for j in range(max(0, i - WINDOW), i):
            if data[j] != data[i]:
                continue
            length = 0
            while (length < MAX_LEN and i + length < n - 1
                   and data[j + length] == data[i + length]):
                length += 1
            if length > best_len:
                best_len = length
                best_off = i - j

        next_byte = data[i + best_len]

        result.append(best_off // 256)
        result.append(best_off % 256)
        result.append(best_len)
        result.append(next_byte)
        i += best_len + 1
    return bytes(result)

def decompress(data):
    result = bytearray()
    for i in range(0, len(data), 4):
        offset = data[i] * 256 + data[i + 1]
        length = data[i + 2]
        next_byte = data[i + 3]
        for _ in range(length):
            result.append(result[len(result) - offset])
        result.append(next_byte)
    return bytes(result)
