
def compress(data):
    result = bytearray()
    i = 0
    while i < len(data):
        byte = data[i]
        count = 1
        while i + count < len(data) and data[i + count] == byte and count < 255:
            count += 1
        result.append(count)
        result.append(byte)
        i += count
    return bytes(result)


def decompress(data):
    result = bytearray()
    for i in range(0, len(data), 2):
        count = data[i]
        byte = data[i + 1]
        for _ in range(count):
            result.append(byte)
    return bytes(result)
