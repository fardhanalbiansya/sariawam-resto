# Laporan pengembangan Sariawam

## Kondisi awal

Proyek berupa CLI Python dengan Rich, linked list untuk menu, antrean FIFO di memori, dan menu persisten dalam `data/menu.txt`. Pencarian, pengurutan harga, pengelolaan menu dan transaksi dijalankan melalui terminal. Belum ada website, database relasional, API HTTP, konfigurasi deployment, atau tes otomatis. Direktori kerja tidak terdeteksi sebagai repositori Git.

## Hasil pengembangan

- Website Flask dengan katalog, pencarian, kategori, pengurutan, pagination, dan halaman pengambilan nomor.
- Tampilan responsif dengan ilustrasi SVG lokal, status stok, dan pembaruan antrean berkala.
- SQLite menyimpan menu, tiket, transaksi dan rincian transaksi. Menu awal diimpor sekali dari file teks.
- Perintah kasir memproses tiket FIFO, mencatat transaksi dan memperbarui stok dalam satu transaksi database. Perintah menu mendukung tambah, ubah, arsip, dan pemulihan.
- CLI dan data awal tetap tersedia. CLI lama menggunakan file teks sendiri; perintah Flask menggunakan database website.
- Dokumentasi instalasi, arsitektur, pengujian dan deployment telah disiapkan.

## Arsitektur dan API

Flask dan Jinja melayani HTML, CSS dan JavaScript lokal. Layanan operasi restoran dan akses SQLite dipisahkan dari route. Waitress merupakan server WSGI produksi. Endpoint tersedia pada `/`, `/ticket`, `/ticket/<number>`, `/api/queue`, dan `/health`. Relasi tabel dan alurnya dijelaskan di [architecture.md](architecture.md).

## Verifikasi

- Ruff: lulus untuk `webapp`, `tests`, dan `wsgi.py`.
- Lima tes unittest: lulus, meliputi katalog, tiket, FIFO, stok, pengelolaan menu, migrasi berulang dan perintah kasir.
- Kompilasi Python dan pemeriksaan XML kedua SVG: lulus.
- Uji HTTP melalui Waitress dengan database sementara: halaman utama dan health check berhasil.
- Pemeriksaan visual browser belum berhasil: browser tidak dapat menjangkau server lokal di lingkungan kerja. Tata letak pada perangkat nyata masih perlu diperiksa.
- Tidak dilakukan audit atau implementasi keamanan siber. Peninjauan keamanan dan privasi masih diperlukan sebelum penggunaan publik.

## Deployment dan tindakan pemilik

Belum online; tidak ada URL website produksi. Panduan [deployment.md](deployment.md) menyiapkan Render dengan satu instance dan disk persisten. Render mensyaratkan layanan berbayar untuk disk persisten. Pemilik perlu menyediakan repositori dan akun hosting, menyetujui biaya, mengatur disk dan DATABASE_PATH, serta memverifikasi URL setelah deployment. Akses operasional kasir memerlukan terminal pada lingkungan yang memakai database yang sama.

README lama menyebut [repositori Kelompok3](https://github.com/dwmrhnz/Kelompok3). URL tersebut berasal dari dokumentasi awal; akses repositori dan kaitannya dengan direktori kerja ini belum terverifikasi.

## Daftar berkas

**Diubah:**

- `README.md`: panduan aplikasi web dan operasional.
- `.gitignore`: mengecualikan lingkungan lokal, database, dan cache.

**Dibuat:**

- `webapp/__init__.py`: aplikasi dan route.
- `webapp/db.py`: koneksi, migrasi, dan impor awal.
- `webapp/services.py`: operasi katalog, antrean, dan transaksi.
- `webapp/commands.py`: perintah kasir dan menu.
- `webapp/templates/base.html`, `home.html`, `ticket.html`, `receipt.html`, `error.html`: halaman website.
- `webapp/static/site.css`, `site.js`: tampilan responsif dan pembaruan antrean.
- `webapp/static/hero-bowl.svg`, `food.svg`: ilustrasi lokal.
- `migrations/001_initial.sql`: skema awal.
- `wsgi.py`, `Procfile`: titik masuk dan perintah layanan.
- `requirements.txt`, `requirements-dev.txt`: dependensi aplikasi dan lint.
- `.env.example`: contoh konfigurasi.
- `tests/test_app.py`: tes otomatis.
- `docs/architecture.md`, `docs/deployment.md`, `docs/project-report.md`: dokumentasi.
- `docs/legacy-readme.md`: salinan README awal.

**Dihapus:** tidak ada berkas proyek yang dihapus.
