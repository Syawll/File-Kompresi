
import os
import time

import rle
import huffman
import lz77

ALGORITHMS = {
    "RLE":     (rle,     ".rle"),
    "Huffman": (huffman, ".huff"),
    "LZ77":    (lz77,    ".kres"),
}

EXT_TO_MODULE = {}
for name in ALGORITHMS:
    module, ext = ALGORITHMS[name]
    EXT_TO_MODULE[ext] = module

SOURCE_EXT = ".txt"


def compress_file(path, algo_name):
    if not path.lower().endswith(SOURCE_EXT):
        raise ValueError("Hanya file .txt yang bisa dikompres: " + path)

    module, ext = ALGORITHMS[algo_name]

    with open(path, "rb") as f:
        data = f.read()

    start = time.perf_counter()
    result = module.compress(data)
    elapsed = time.perf_counter() - start

    with open(path + ext, "wb") as f:
        f.write(result)

    if len(data) > 0:
        ratio = (1 - len(result) / len(data)) * 100
    else:
        ratio = 0.0

    return {
        "file": path, "mode": "Kompres " + algo_name,
        "size_in": len(data), "size_out": len(result),
        "ratio": ratio, "time": elapsed,
    }


def decompress_file(path):
    ext = os.path.splitext(path)[1].lower()
    if ext not in EXT_TO_MODULE:
        raise ValueError("Ekstensi tidak dikenali (harus .rle/.huff/.kres): " + path)

    with open(path, "rb") as f:
        data = f.read()

    start = time.perf_counter()
    result = EXT_TO_MODULE[ext].decompress(data)
    elapsed = time.perf_counter() - start

    out_path = path[:-len(ext)]
    if os.path.exists(out_path):
        base, e = os.path.splitext(out_path)
        out_path = base + "_restored" + e

    with open(out_path, "wb") as f:
        f.write(result)

    return {
        "file": path, "mode": "Dekompres",
        "size_in": len(data), "size_out": len(result),
        "ratio": None, "time": elapsed,
    }


def compress_folder(folder, algo_name):
    results = []
    for dirpath, _, filenames in os.walk(folder):
        for name in sorted(filenames):
            if name.lower().endswith(SOURCE_EXT):
                results.append(compress_file(os.path.join(dirpath, name), algo_name))
    return results


def decompress_folder(folder):
    results = []
    for dirpath, _, filenames in os.walk(folder):
        for name in sorted(filenames):
            if os.path.splitext(name)[1].lower() in EXT_TO_MODULE:
                results.append(decompress_file(os.path.join(dirpath, name)))
    return results


if __name__ == "__main__":
    from gui import App
    App().mainloop()