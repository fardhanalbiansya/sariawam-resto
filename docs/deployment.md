# Deployment dengan Render

Website belum diterbitkan. Contoh ini memakai satu web service Python dan disk persisten agar SQLite tetap ada setelah restart. Render mensyaratkan layanan berbayar untuk disk persisten; pemilik perlu memilih paket dan menyetujui biaya sebelum membuat layanan.

## Persiapan

1. Simpan proyek di repositori Git milik Anda. Jangan sertakan `.env`, `.venv`, atau database lokal.
2. Di Render, buat Web Service dari repositori dan pilih runtime Python.
3. Gunakan build command `pip install -r requirements.txt` dan start command `waitress-serve --listen=0.0.0.0:$PORT wsgi:app`.
4. Tambahkan disk persisten dengan mount path `/var/data`. Atur `DATABASE_PATH` ke `/var/data/sariawam.sqlite3` pada environment service. Gunakan satu instance.
5. Atur health check path ke `/health`, lalu jalankan deploy. Aplikasi membuat skema dan mengimpor menu hanya jika database belum diinisialisasi.
6. Setelah layanan siap, buka URL HTTPS yang diberikan Render. Periksa katalog, pembuatan tiket, dan status antrean. Jalankan perintah kasir melalui shell layanan jika paket menyediakan akses shell, atau melalui lingkungan operasional yang mengakses database persisten yang sama.
7. Jika memiliki domain, tambahkan domain melalui dashboard Render dan ikuti petunjuk DNS dari Render.

## Operasional

Simpan cadangan SQLite di lokasi terpisah dan uji pemulihannya sebelum digunakan secara nyata. Gunakan mekanisme backup SQLite ketika database sedang aktif. Jangan menjalankan dua instance dengan salinan database yang berbeda. Untuk deployment tanpa disk persisten, gunakan rancangan database bersama terlebih dahulu; filesystem layanan biasa dapat hilang saat redeploy.

Dokumentasi resmi: [Flask di Render](https://render.com/docs/deploy-flask), [disk persisten](https://render.com/docs/disks), [Waitress di Flask](https://flask.palletsprojects.com/en/stable/deploying/waitress/).
