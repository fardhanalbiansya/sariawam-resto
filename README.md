# Sariawam Resto

Website katalog dan antrean restoran berbasis Flask dan SQLite. Pengunjung dapat mencari menu, melihat stok, mengambil nomor, dan memantau antrean. Petugas melayani tiket dan mengelola menu melalui perintah terminal.

## Teknologi dan arsitektur

Python, Flask, Jinja, SQLite, CSS, JavaScript, dan SVG lokal. Waitress menjalankan aplikasi di produksi. Logika operasi restoran berada di `webapp/services.py`; route, penyimpanan, dan perintah petugas dipisahkan. Lihat [arsitektur](docs/architecture.md).

Ringkasan perubahan dan hasil pemeriksaan tersedia di [laporan pengembangan](docs/project-report.md).

## Struktur

~~~text
webapp/
  __init__.py       aplikasi dan route
  services.py       katalog, antrean, transaksi
  db.py             koneksi dan migrasi
  commands.py       perintah petugas
  templates/        halaman HTML
  static/           CSS, JavaScript, ilustrasi SVG
migrations/         skema database
data/menu.txt       menu awal dan data CLI lama
modules/            linked list dan antrean CLI lama
main.py             aplikasi CLI lama
wsgi.py             titik masuk website
tests/              pengujian otomatis
docs/               arsitektur, deployment, README lama
~~~

## Menjalankan secara lokal

Gunakan Python 3.11 atau lebih baru. Di PowerShell:

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m flask --app wsgi run
~~~

Buka http://127.0.0.1:5000. Aplikasi membuat `instance/sariawam.sqlite3` pada penggunaan pertama dan mengimpor menu dari `data/menu.txt`. Untuk lokasi lain, tetapkan variabel lingkungan DATABASE_PATH sebelum menjalankan aplikasi. Contoh ada di [.env.example](.env.example); berkas tersebut tidak dimuat otomatis.

## Operasional kasir

Jalankan dari direktori proyek dengan DATABASE_PATH yang sama dengan website:

~~~powershell
.\.venv\Scripts\python.exe -m flask --app wsgi menu-list
.\.venv\Scripts\python.exe -m flask --app wsgi serve-next
.\.venv\Scripts\python.exe -m flask --app wsgi menu-add
.\.venv\Scripts\python.exe -m flask --app wsgi menu-update 1 --category "Makanan Utama" --name "Nasi Ayam Bakar" --price 20000 --stock 30
.\.venv\Scripts\python.exe -m flask --app wsgi menu-archive 1
.\.venv\Scripts\python.exe -m flask --app wsgi menu-archive 1 --restore
~~~

Serve-next meminta item dan jumlah, menampilkan total, lalu meminta konfirmasi. Stok dan tiket berubah ketika transaksi dikonfirmasi. Tiket tanpa pesanan dapat ditandai selesai. Pengarsipan menyembunyikan menu tanpa menghapus riwayat transaksi.

CLI lama tetap dapat dijalankan dengan `python main.py`. CLI lama memakai file teks tersendiri; untuk website gunakan perintah Flask agar data tidak terpisah. Dokumentasi awal tersedia di [docs/legacy-readme.md](docs/legacy-readme.md).

## Database dan migrasi

Migrasi awal berada di `migrations/001_initial.sql`. Aplikasi menerapkan migrasi saat mulai dan hanya mengimpor menu saat database baru dibuat. Jangan mengganti database aktif dengan file menu awal. Cadangkan database sebelum perubahan skema. Detail relasi dan API ada di [arsitektur](docs/architecture.md).

## Pengujian

~~~powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\ruff.exe check webapp tests wsgi.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m compileall -q webapp wsgi.py modules main.py
~~~

Pengujian memakai database sementara. Website tidak memerlukan bundler frontend.

## Produksi dan deployment

~~~text
waitress-serve --listen=0.0.0.0:8000 wsgi:app
~~~

Untuk Render, gunakan build command `pip install -r requirements.txt`, start command pada [panduan deployment](docs/deployment.md), dan disk persisten untuk SQLite. Deployment memerlukan akun pemilik dan persetujuan biaya disk. Website belum dipublikasikan dari proyek ini.

## Batas penggunaan

Website menyediakan katalog dan tiket publik; pengelolaan kasir dilakukan melalui terminal di lingkungan yang memiliki database. Untuk penggunaan nyata, lakukan peninjauan keamanan dan privasi oleh pihak yang berwenang sebelum publikasi. SQLite ditujukan untuk satu instance dengan beban kecil.

