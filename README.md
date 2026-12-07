# File Compressor

## Fitur

- Kompres dan dekompres file maupun folder
- Pilih banyak file sekaligus (Ctrl/Shift)
- File manager berbentuk pohon dengan lazy loading
- Tabel hasil: ukuran awal, ukuran hasil, rasio kompresi, dan waktu proses
- Hasil dekompresi tidak menimpa file asli (bentuknya _restored)

## Struktur Proyek

- main.py
- gui.py
- rle.py
- huffman.py
- lz77.py

## Cara Menjalankan

1. Klik Pilih Folder lalu pilih folder yang berisi file
2. Pilih file atau folder pada file manager
3. Pilih algoritma pada kotak Algoritma
4. Klik Kompres atau Dekompres
5. Lihat hasilnya pada tabel Hasil

## Catatan dan Keterbatasan

- Hanya file txt yang bisa dikompres
- Implementasi dibuat sederhana, tidak dioptimalkan untuk file besar
- LZ77 memakai pencarian brute force sehingga kompresi lambat pada file besar
- Proses berjalan di thread utama, jadi jendela bisa tampak tidak merespons saat memproses file besar
