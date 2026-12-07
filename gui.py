
import os
import time
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

import main

SHOWN_EXT = (".txt", ".rle", ".huff", ".kres")

def fmt_size(n):
    if n < 1024:
        return f"{n} B"
    if n < 1024 * 1024:
        return f"{n / 1024:.2f} KB"
    return f"{n / 1024 / 1024:.2f} MB"

def entry_sort_key(entry):
    return (not entry.is_dir(), entry.name.lower())

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("File Compressor")
        self.geometry("900x650")

        self.root_dir = os.path.expanduser("~")
        self.make_toolbar()
        self.make_file_manager()
        self.make_result_table()
        self.load_root()

    def make_toolbar(self):
        bar = ttk.Frame(self)
        bar.pack(fill="x", padx=8, pady=6)

        ttk.Button(bar, text="Pilih Folder...", command=self.choose_root).pack(side="left")
        ttk.Button(bar, text="Refresh", command=self.refresh).pack(side="left", padx=4)

        ttk.Label(bar, text="Algoritma:").pack(side="left", padx=(16, 4))
        self.algo_var = tk.StringVar(value="RLE")
        ttk.Combobox(bar, textvariable=self.algo_var, state="readonly", width=10,
                     values=list(main.ALGORITHMS.keys())).pack(side="left")

        ttk.Button(bar, text="Kompres", command=self.compress_selected).pack(side="left", padx=(16, 4))
        ttk.Button(bar, text="Dekompres", command=self.decompress_selected).pack(side="left")

    def make_file_manager(self):
        frame = ttk.LabelFrame(self, text="File Manager (Ctrl/Shift untuk pilih banyak)")
        frame.pack(fill="both", expand=True, padx=8, pady=4)

        self.tree = ttk.Treeview(frame, columns=("size", "modified"),
                                 selectmode="extended")
        self.tree.heading("#0", text="Nama")
        self.tree.heading("size", text="Ukuran")
        self.tree.heading("modified", text="Diubah")
        self.tree.column("#0", width=450)
        self.tree.column("size", width=100, anchor="e")
        self.tree.column("modified", width=150)

        scroll = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        self.tree.bind("<<TreeviewOpen>>", self.on_open)

    def make_result_table(self):
        frame = ttk.LabelFrame(self, text="Hasil")
        frame.pack(fill="both", expand=True, padx=8, pady=6)

        cols = ("file", "mode", "size_in", "size_out", "ratio", "time")
        self.result = ttk.Treeview(frame, columns=cols, show="headings", height=8)
        heads = {"file": "File", "mode": "Proses", "size_in": "Ukuran Awal",
                 "size_out": "Ukuran Hasil", "ratio": "Rasio", "time": "Waktu"}
        widths = {"file": 330, "mode": 130, "size_in": 90,
                  "size_out": 90, "ratio": 70, "time": 80}
        for c in cols:
            self.result.heading(c, text=heads[c])
            self.result.column(c, width=widths[c], anchor="w" if c in ("file", "mode") else "e")

        scroll = ttk.Scrollbar(frame, orient="vertical", command=self.result.yview)
        self.result.configure(yscrollcommand=scroll.set)
        self.result.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

    def load_root(self):
        self.tree.delete(*self.tree.get_children())
        self.tree.insert("", "end", iid=self.root_dir, text=self.root_dir, open=True)
        self.populate(self.root_dir)

    def populate(self, parent):
        self.tree.delete(*self.tree.get_children(parent))
        try:
            entries = sorted(os.scandir(parent), key=entry_sort_key)
        except (PermissionError, OSError):
            return

        for e in entries:
            if e.name.startswith("."):
                continue
            if e.is_dir():
                self.tree.insert(parent, "end", iid=e.path, text="📁 " + e.name)
                self.tree.insert(e.path, "end", iid=e.path + "/__dummy__")
            elif e.name.lower().endswith(SHOWN_EXT):
                st = e.stat()
                modified = time.strftime("%Y-%m-%d %H:%M", time.localtime(st.st_mtime))
                self.tree.insert(parent, "end", iid=e.path, text="📄 " + e.name,
                                 values=(fmt_size(st.st_size), modified))

    def on_open(self, event):
        self.populate(self.tree.focus())

    def choose_root(self):
        folder = filedialog.askdirectory(initialdir=self.root_dir)
        if folder:
            self.root_dir = folder
            self.load_root()

    def refresh(self, node=None):
        node = node or self.root_dir
        opened = []
        for c in self.tree.get_children(node):
            if self.tree.item(c, "open"):
                opened.append(c)
        self.populate(node)
        for c in opened:
            if self.tree.exists(c):
                self.tree.item(c, open=True)
                self.refresh(c)

    def compress_selected(self):
        self.run("compress")

    def decompress_selected(self):
        self.run("decompress")

    def run(self, mode):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Info", "Pilih dulu file atau folder di file manager.")
            return

        algo = self.algo_var.get()
        for path in selected:
            try:
                if os.path.isdir(path):
                    if mode == "compress":
                        results = main.compress_folder(path, algo)
                    else:
                        results = main.decompress_folder(path)
                else:
                    if mode == "compress":
                        results = [main.compress_file(path, algo)]
                    else:
                        results = [main.decompress_file(path)]
            except Exception as err:
                messagebox.showerror("Error", str(err))
                continue

            for r in results:
                self.add_result(r)
                self.update()

        self.refresh()

    def add_result(self, r):
        ratio = "-" if r["ratio"] is None else f"{r['ratio']:.1f}%"
        self.result.insert("", "end", values=(
            r["file"], r["mode"], fmt_size(r["size_in"]), fmt_size(r["size_out"]),
            ratio, f"{r['time'] * 1000:.1f} ms"))
