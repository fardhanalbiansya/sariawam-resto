# Arsitektur Sariawam

Website memakai monolith Flask. HTML dirender di server dengan Jinja; CSS dan JavaScript lokal menangani layout responsif dan pembaruan status antrean. Tidak ada proses build JavaScript.

## Alur

1. Pengunjung membuka `/`. Route membaca katalog dan ringkasan antrean melalui `webapp.services`.
2. Form `/ticket` mencatat nama dan jenis layanan ke SQLite. Nomor dibuat oleh database dan ditampilkan pada halaman konfirmasi.
3. Halaman katalog membaca `/api/queue` setiap 15 detik untuk memperbarui nomor terdepan dan jumlah pelanggan.
4. Petugas menjalankan perintah Flask `serve-next` di lingkungan tempat database berada. Perintah mengambil tiket pertama, menyusun pesanan, dan meminta konfirmasi.
5. Layanan mencatat transaksi dan rincian harga saat transaksi, mengurangi stok, serta menyelesaikan tiket dalam satu transaksi SQLite.

## Komponen

- `webapp/__init__.py`: pembuatan aplikasi, route HTML dan API ringkas.
- `webapp/services.py`: aturan menu, antrean FIFO, dan transaksi.
- `webapp/db.py`: koneksi, migrasi, serta impor menu awal.
- `webapp/commands.py`: antarmuka terminal untuk petugas.
- `webapp/templates` dan `webapp/static`: tampilan dan aset lokal.
- `migrations/001_initial.sql`: skema awal. `PRAGMA user_version` melacak versi migrasi.

## Data

`menu` menyimpan kategori, nama, harga, stok, dan status aktif. `tickets` menyimpan pelanggan, jenis layanan, status, serta waktu. `sales` terhubung ke satu tiket; `sale_items` menyimpan menu, jumlah dan harga pada saat transaksi. Indeks status dan ID tiket mendukung pembacaan FIFO.

Migrasi pertama mengimpor `data/menu.txt` hanya ketika database baru dibuat. Perubahan berikutnya pada database web tidak disalin kembali ke file teks. CLI lama tetap tersedia melalui `main.py` dan menggunakan file teks secara terpisah. Untuk operasional website, gunakan perintah Flask agar stok dan antrean tetap konsisten.

SQLite cocok untuk satu instance aplikasi dengan volume penulisan kecil. Untuk beberapa instance atau beban tulis tinggi, rencanakan migrasi ke database layanan bersama sebelum menambah instance.

## API

| Metode | Alamat | Hasil |
| --- | --- | --- |
| GET | `/` | Katalog dengan parameter `q`, `category`, `sort`, `page` |
| GET, POST | `/ticket` | Form dan pembuatan tiket |
| GET | `/ticket/<number>` | Konfirmasi nomor |
| GET | `/api/queue` | JSON `first` dan `count` |
| GET | `/health` | Status aplikasi dan akses database |
