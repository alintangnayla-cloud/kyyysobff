# Kyystarboyzz Obfuscator

Web UI dan engine Python Luau. Jalankan `python server.py`, lalu buka http://localhost:8000. Python 3.10+ dibutuhkan; tidak perlu instal dependensi untuk web. Pilih mode, masukkan kode Luau, lalu proses dan salin atau unduh hasilnya. Endpoint `POST /api/obfuscate` menerima JSON `{ "source": "...", "mode": "lightweight" }`; mode lain `native` dan `vm`.

Deploy sebagai layanan Python yang menjalankan `python server.py`; aplikasi bind ke 0.0.0.0 dan membaca `PORT`. Bukan hosting HTML statis saja. Ini server untuk demo/privat, bukan hardened production: sebelum publik tambahkan HTTPS, login, rate limit, isolasi worker/container, batas memori/CPU, reverse proxy dan kebijakan privasi. Source dikirim ke server; aplikasi tidak sengaja menyimpannya, tetapi operator/hosting dapat mengakses request. Data dashboard adalah ilustrasi, manajemen proyek/keys belum diimplementasikan.

Engine mendukung sebagian Luau saja; uji hasil di Roblox Studio. Obfuscation tidak menjamin kerahasiaan dan bukan pengganti kontrol keamanan server. VM dapat lebih lambat dan besar.

Lisensi engine pihak ketiga disertakan di `engine/LICENSE`; pemberitahuan hak cipta wajib dipertahankan sesuai lisensi MIT.
