# Pembagian Tugas & Petunjuk Pengerjaan — Flaskr

Dokumen ini untuk tim **3 orang**:

| Orang | Peran | File yang dipegang |
|---|---|---|
| **Orang 1** | Auth & Keamanan | `flaskr/auth.py`, `flaskr/__init__.py`, test auth |
| **Orang 2** | Post, Database & Kualitas | `flaskr/blog.py`, `flaskr/db.py`, `flaskr/schema.sql`, test post/db |
| **Orang 3** (tambahan) | Modernisasi UI/UX | `flaskr/templates/**`, `flaskr/static/**` |

Target akhir: aplikasi login + postingan yang aman, teruji, dan tampilannya modern (referensi X/Twitter).

> **Cara membaca dokumen ini:** setiap orang punya tabel **“Bagian yang direfactor”**. Tabel itu menjawab tiga hal: bagian kode mana, kenapa harus diubah (dampaknya), dan perbaikannya apa. Kolom **Jenis** membedakan:
> - **Refactor aman** = perilaku aplikasi tetap sama, kode jadi lebih benar/rapi.
> - **Perbaikan bug** = perilaku berubah karena sebelumnya salah.
> - **Keamanan / Fitur** = menambah perlindungan atau kemampuan baru.
>
> Kerjakan **refactor aman lebih dulu**, lalu perbaikan bug, lalu fitur. Jangan mencampur semuanya dalam satu PR besar.

---

## 0. Prasyarat (dilakukan semua orang, sekali saja)

```bash
git clone https://github.com/ItsDannz/FP-EPL3.git flaskr-app
cd flaskr-app
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[test]"
flask --app flaskr init-db
pytest
flask --app flaskr run --debug
```

Semua harus melihat **24 passed** dan aplikasi terbuka di `http://127.0.0.1:5000` sebelum mulai bekerja.

---

## 1. Aturan main (wajib disepakati di awal)

1. **Satu orang = satu area file.** Jangan mengedit file milik orang lain tanpa memberi tahu di grup/issue.
2. **Jangan push langsung ke `main`.** Selalu lewat branch + Pull Request (PR).
3. **Setiap PR wajib `pytest` lulus** dan direview minimal 1 orang lain.
4. **Sinkronkan `main` setiap hari** sebelum mulai kerja.
5. **PR kecil lebih baik** daripada satu PR raksasa. Satu PR = satu tujuan.
6. **Kontrak data tidak boleh diubah sepihak** (nama field form, nama endpoint, nama hidden input CSRF).

### Pembagian kepemilikan file

| Area | File | Pemilik |
|---|---|---|
| Auth & config | `flaskr/auth.py`, `flaskr/__init__.py` | Orang 1 |
| Test auth/config | `tests/test_auth.py`, `tests/test_factory.py`, `tests/test_csrf.py` (baru) | Orang 1 |
| Post & database | `flaskr/blog.py`, `flaskr/db.py`, `flaskr/schema.sql` | Orang 2 |
| Test post/db | `tests/test_blog.py`, `tests/test_db.py`, `tests/conftest.py` | Orang 2 |
| Tampilan | `flaskr/templates/**`, `flaskr/static/**` | Orang 3 |
| Shared | `pyproject.toml`, `README.rst`, dokumen ini | Diskusikan dulu |

Kalau butuh perubahan di file milik orang lain: buat issue/chat, jelaskan perubahan, tunggu pemiliknya yang commit (atau minta izin tertulis).

---

## 2. Kontrak kerja bersama (bekukan sebelum coding)

Ini mencegah merge conflict dan fitur saling merusak.

### Nama field form (tidak berubah)

| Form | Field |
|---|---|
| Register / Login | `username`, `password` |
| Create / Update post | `title`, `body` |

### CSRF

- Pakai **Flask-WTF** (`CSRFProtect`).
- Hidden input di **semua** form POST:
  ```html
  <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
  ```
- Konfigurasi test: `WTF_CSRF_ENABLED = False` di `tests/conftest.py`, kecuali test khusus CSRF.

### Nama endpoint (pakai ini, bukan alias)

`auth.login`, `auth.register`, `auth.logout`, `blog.index`, `blog.create`, `blog.update`, `blog.delete`.

Alias `url_for('index')` akan dihapus pada PR Orang 1.

### Teks/link yang tidak boleh dihilangkan oleh UI

Test lama bergantung pada ini. Kalau diubah, test harus diubah di PR yang sama.

- Halaman anonymous: teks **`Log In`** dan **`Register`**.
- Feed: teks **`by <username> on YYYY-MM-DD`** dan body multi-baris.
- Link edit: `href="/1/update"`.
- Tombol submit form tetap mengirim field di atas.

### Git

- Branch: `feature/auth-security`, `feature/post-db`, `feature/ui-modern`.
- Commit: `feat: ...`, `fix: ...`, `test: ...`, `docs: ...`, `refactor: ...`.
- Merge: squash merge ke `main`.

---

## 3. Peta cepat: siapa merefactor apa

| Orang | Refactor aman (perilaku sama) | Perbaikan bug / keamanan |
|---|---|---|
| **1** | `SELECT *` → kolom tertentu; hapus `/hello`; hapus route `/` duplikat; `url_for('index')` → `blog.index` | Secret key, CSRF, logout POST, pesan login generik, `.get()` form, batas panjang, flag cookie |
| **2** | Rename `get_post(id)` → `post_id`; satukan validasi create/update; rapikan docstring `db.py` | FK SQLite, index, pagination, `.get()` form, halaman error, test baru |
| **3** | Struktur ulang template & CSS (tampilan baru, alur tetap) | Token CSRF di form, kontrol pagination, aksesibilitas, counter karakter, halaman error |

Urutan yang disarankan per orang: **refactor aman dulu → perbaikan bug → fitur baru**.

---

## 4. Urutan pengerjaan tim (4 sesi)

| Sesi | Semua orang | Output |
|---|---|---|
| 1 | Setup, baca dokumen ini, buat issue masing-masing, bekukan kontrak | Repo jalan, daftar tugas jelas |
| 2 | Kerja paralel di branch masing-masing | PR pertama tiap orang |
| 3 | Integrasi: CSRF + form UI, pagination + tombol UI, halaman error | PR integrasi |
| 4 | QA bersama, demo, merge, push `main` | Aplikasi final |

**Urutan merge yang disarankan:**
1. Orang 1 — config + CSRF backend (PR kecil).
2. Orang 2 — FK + index + pagination.
3. Orang 3 — UI (boleh paralel, tapi token CSRF dan kontrol pagination digabung di sesi 3).
4. PR integrasi/QA.

---

# ORANG 1 — Auth & Keamanan

Estimasi: 6–8 jam. Fokus file: `flaskr/auth.py`, `flaskr/__init__.py`, `tests/test_auth.py`, `tests/test_factory.py`.

## 5.1 Bagian yang direfactor (dan alasannya)

| No | Bagian | Masalah sekarang | Kenapa harus diubah (alasan/dampak) | Perbaikan | Jenis |
|---|---|---|---|---|---|
| 1 | `flaskr/__init__.py:11` | `SECRET_KEY="dev"` hardcoded | Kunci ini publik. Siapa pun bisa membuat cookie session palsu `{"user_id": 1}` dan masuk sebagai user lain. Saya sudah membuktikannya: `/create` merespons 200 dengan cookie palsu. | Ambil dari `os.environ["SECRET_KEY"]` / `instance/config.py`; tolak jalan saat produksi kalau masih kosong/`"dev"`. | Keamanan |
| 2 | `flaskr/__init__.py:9-14` | Flag cookie tidak diatur | Session cookie belum `Secure`/`SameSite`/`HttpOnly` eksplisit, sehingga lebih mudah disadap atau dipakai lintas situs. | `SESSION_COOKIE_HTTPONLY=True`, `SESSION_COOKIE_SAMESITE="Lax"`, `SESSION_COOKIE_SECURE=True` saat produksi. | Keamanan |
| 3 | `flaskr/__init__.py:26-28` + `tests/test_factory.py:10-12` | Route `/hello` sisa percobaan | Tidak dipakai aplikasi; menambah kode dan test yang harus dirawat tanpa manfaat. | Hapus route dan test-nya. | Refactor aman |
| 4 | `flaskr/__init__.py:46` + `flaskr/blog.py:16` | Dua endpoint untuk URL `/` (`blog.index` dan alias `index`) | Dua route untuk alamat yang sama membingungkan; `url_for('index')` hanya ada karena alias. Perubahan routing rawan salah. | Ganti semua `url_for('index')` → `url_for('blog.index')`, lalu hapus `add_url_rule("/", endpoint="index")`. | Refactor aman |
| 5 | `flaskr/auth.py:54-55, 88-89` | `request.form["username"]` / `["password"]` | Kalau field tidak dikirim, Flask melempar 400 Bad Request, bukan pesan validasi. Sudah saya cek: POST tanpa field → 400. | `request.form.get("username", "")`, idem password, lalu validasi seperti biasa. | Perbaikan bug |
| 6 | `flaskr/auth.py:41-43` | `SELECT * FROM user` | Kolom `password` (hash) ikut dimuat ke `g.user` setiap request padahal hanya `id` dan `username` yang dipakai. Memperbesar risiko kebocoran data. | `SELECT id, username FROM user WHERE id = ?`. | Refactor aman |
| 7 | `flaskr/auth.py:59-62` | Validasi hanya “kosong/tidak kosong” | Username 10.000 karakter dan password 1 karakter diterima; layout rusak dan password lemah. | Batas username 3–32, password 8–128; pesan error spesifik. | Keamanan |
| 8 | `flaskr/auth.py:96-99` | Pesan “Incorrect username.” vs “Incorrect password.” | Membocorkan username mana yang terdaftar, memudahkan penyerang fokus menebak password. | Satu pesan generik: `Incorrect username or password.`; sesuaikan test. | Keamanan |
| 9 | `flaskr/auth.py:112-116` + `templates/base.html:9` | Logout lewat `GET` | Cukup `<img src="/auth/logout">` dari situs lain untuk memaksa user logout (CSRF logout). | Jadikan `POST` + token CSRF; ganti link menjadi form kecil. | Keamanan |
| 10 | Semua form POST (`auth.py:46,84`; `blog.py:60,86,113`) | Tidak ada token CSRF | Situs lain bisa mengirim POST create/delete memakai cookie korban yang sedang login. | `CSRFProtect(app)` + hidden `csrf_token` di semua form (koordinasi Orang 3). | Keamanan |
| 11 | `flaskr/auth.py:84-109` | Tidak ada batas percobaan login | Script bisa menebak password terus-menerus. | Rate limit per IP+username (mis. 10/menit). | Fitur (prioritas rendah) |

**Catatan penting:**
- No. 1–6 **wajib**; No. 7–10 mengubah perilaku dan test, jadi kerjakan di PR terpisah dari refactor aman.
- No. 11 boleh ditunda kalau waktu mepet.
- `GET /auth/logout` setelah diubah harus **405**, bukan redirect.

## 5.2 Langkah pengerjaan Orang 1

1. **PR 1 — refactor aman** (tanpa ubah perilaku):
   - `SELECT id, username`.
   - Hapus `/hello` + test.
   - Hapus route duplikat, ganti `url_for` ke `blog.index`.
   - Jalankan `pytest`. Harus tetap **24 passed**.
2. **PR 2 — secret key + cookie flags**:
   - Tambahkan pembacaan environment dan penolakan key default.
   - Perbarui README cara menjalankan:
     ```bash
     export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
     flask --app flaskr run --debug
     ```
   - Test `create_app({"TESTING": True})` harus tetap jalan tanpa environment.
3. **PR 3 — CSRF**:
   - Tambah `flask-wtf` ke `pyproject.toml`.
   - `CSRFProtect(app)`.
   - Minta Orang 3 menambahkan hidden input di template; atau tambahkan sendiri kalau template belum berubah.
   - `tests/conftest.py`: `WTF_CSRF_ENABLED=False` (koordinasi Orang 2).
4. **PR 4 — logout POST + pesan login generik + `.get()` + batas panjang**.
5. **Test baru**: field hilang, pesan generik, logout GET → 405, CSRF menolak POST tanpa token.

## 5.3 Kriteria selesai Orang 1

- [ ] Tanpa `SECRET_KEY`, aplikasi produksi menolak jalan.
- [ ] Cookie palsu tidak lagi diterima.
- [ ] Semua POST tanpa CSRF ditolak; form yang punya token berhasil.
- [ ] `GET /auth/logout` → 405; logout lewat tombol berhasil.
- [ ] Login salah selalu memberi pesan yang sama.
- [ ] POST tanpa field → halaman validasi, bukan 400.
- [ ] `pytest` lulus, termasuk test baru.

---

# ORANG 2 — Post, Database & Kualitas

Estimasi: 6–8 jam. Fokus file: `flaskr/blog.py`, `flaskr/db.py`, `flaskr/schema.sql`, `tests/test_blog.py`, `tests/test_db.py`, `tests/conftest.py`.

## 6.1 Bagian yang direfactor (dan alasannya)

| No | Bagian | Masalah sekarang | Kenapa harus diubah (alasan/dampak) | Perbaikan | Jenis |
|---|---|---|---|---|---|
| 1 | `flaskr/db.py:14-18` + `schema.sql:19` | Foreign key dideklarasikan tapi tidak aktif | SQLite tidak menegakkan FK secara default. Saya cek `PRAGMA foreign_keys` = 0, dan insert `author_id=999` berhasil. Post itu hilang dari feed karena JOIN tidak menemukan user. | Jalankan `PRAGMA foreign_keys = ON` setiap koneksi dibuat. | Perbaikan bug |
| 2 | `flaskr/schema.sql:13-20` | Tidak ada index | Feed mengurutkan `created` dan join lewat `author_id`; tanpa index SQLite memindai seluruh tabel dan sort setiap request. | Tambah `idx_post_created` dan `idx_post_author`. | Refactor aman (perlu `init-db` ulang) |
| 3 | `flaskr/blog.py:20-24` | `SELECT` semua post tanpa `LIMIT` | Dengan 10.000 post, setiap buka halaman mengambil dan merender semuanya; halaman makin lambat. | `LIMIT 50 OFFSET ?` + parameter `page` yang divalidasi. | Fitur/perbaikan skala |
| 4 | `flaskr/blog.py:65-66, 92-94` | `request.form["title"]` / `["body"]` | Field hilang → 400 Bad Request, bukan pesan validasi. | `request.form.get("title", "")` dan validasi terpusat. | Perbaikan bug |
| 5 | `flaskr/blog.py:64-81` vs `92-108` | Blok validasi + insert/update duplikat | Aturan validasi harus diubah di dua tempat; gampang jadi tidak konsisten. | Helper `validate_post(title, body)` dipakai create dan update. | Refactor aman |
| 6 | `flaskr/blog.py:28` | Parameter `get_post(id)` membayangi builtin `id` | Nama membingungkan dan rawan salah pakai. | Rename menjadi `post_id`; semua pemanggil ikut diubah. | Refactor aman |
| 7 | `flaskr/blog.py:51-56` + belum ada handler | `abort(403/404)` memakai halaman default Werkzeug | Tampilan tidak konsisten dan detail internal bisa terlihat. | Tambah `@app.errorhandler` (koordinasi Orang 1 karena di `__init__.py`) + template dari Orang 3. | Fitur/UX |
| 8 | Test post/db | Belum ada test field hilang, FK, pagination, error page | Logika berisiko (data, otorisasi, skala) tidak punya test yang gagal saat rusak. | Tambah test untuk tiap perbaikan di atas. | Kualitas |
| 9 | `flaskr/db.py:33-45` | Docstring `init_db` dan `init_db_command` sama | Duplikasi kecil; membingungkan saat dibaca. | Bedakan: satu “buat ulang database”, satu “perintah CLI”. | Refactor aman |

**Jangan diubah tanpa diskusi:** body post boleh kosong. Test sekarang memang mengirim `body=""` dan mengharapkan sukses. Kalau ingin body wajib, itu keputusan produk dan test harus diubah bersama.

## 6.2 Langkah pengerjaan Orang 2

1. **PR 1 — refactor aman**:
   - Rename `id` → `post_id`.
   - Satukan validasi create/update.
   - Rapikan docstring.
   - `pytest` tetap lulus.
2. **PR 2 — database benar**:
   - `PRAGMA foreign_keys = ON`.
   - Index di schema.
   - Jalankan `flask --app flaskr init-db` ulang.
   - Test: insert author tidak valid harus gagal.
3. **PR 3 — form aman + pagination**:
   - `.get()` dan batas title 200 / body 10.000.
   - Pagination 50 per halaman; kirim data halaman ke template (koordinasi Orang 3).
   - Test: buat > 50 post, cek halaman 1 dan 2.
4. **PR 4 — halaman error**:
   - Minta Orang 1 menambahkan handler di `__init__.py`; sediakan test 403/404.
   - Template dari Orang 3.
5. **Test baru** untuk semua poin di atas.

## 6.3 Kriteria selesai Orang 2

- [ ] Insert post dengan author tidak valid ditolak database.
- [ ] Index dibuat oleh `init-db`.
- [ ] Feed maksimal 50 post per halaman; halaman 2 benar.
- [ ] POST tanpa field → validasi, bukan 400.
- [ ] Create dan update memakai aturan validasi yang sama.
- [ ] 403/404 memakai template sendiri.
- [ ] `pytest` lulus, termasuk test baru.

---

# ORANG 3 — Modernisasi UI/UX

Estimasi: 8–12 jam. Fokus file: `flaskr/templates/**` dan `flaskr/static/**`. **Tidak mengubah logika Python.**

## 7.1 Bagian yang direfactor (dan alasannya)

| No | Bagian | Masalah sekarang | Kenapa harus diubah (alasan/dampak) | Perbaikan | Jenis |
|---|---|---|---|---|---|
| 1 | `flaskr/templates/base.html:1-24` | Tidak ada `<html>`, `<head>`, meta viewport, atau struktur halaman | Tampilan tidak responsif di HP dan tidak punya fondasi layout (sidebar/feed/kolom kanan). | Tulis ulang shell: `<!doctype html>`, `lang`, viewport, sidebar, main, topbar. | Refactor UI |
| 2 | `flaskr/static/style.css:1-...` | CSS lama: heading serif, nav abu-abu, lebar 960px | Terlihat jadul, tidak modern, dan tidak mendukung HP atau dark mode. | Tulis ulang dengan CSS variables, layout X-like, responsif, terang/gelap. | Refactor UI |
| 3 | `flaskr/templates/blog/index.html` | Tidak ada avatar/identitas, pemisah `<hr>`, tanpa empty state | Feed sulit dipindai; user tidak tahu siapa penulisnya. | Kartu post dengan avatar inisial, nama + `@username` + tanggal, body multi-baris, empty state. | Refactor UI |
| 4 | `flaskr/templates/blog/create.html` & `update.html` | Form polos label + input | Tidak terasa seperti composer media sosial; tidak ada counter atau grouping aksi. | Composer: judul + body, footer Cancel/Post, danger zone Delete, counter karakter. | Refactor UI |
| 5 | `flaskr/templates/auth/login.html` & `register.html` | Form polos tanpa `autocomplete`, tanpa link antar halaman | Kurang nyaman dipakai dan rawan salah input di HP. | Kartu auth terpusat, label, `autocomplete`, tombol full-width, link switch. | Refactor UI |
| 6 | Semua form POST | Belum ada hidden token CSRF | Tanpa token, semua POST akan ditolak setelah Orang 1 mengaktifkan CSRF. | Tambahkan `<input type="hidden" name="csrf_token" value="{{ csrf_token() }}">`. | Integrasi keamanan |
| 7 | `index.html` | Belum ada kontrol halaman | Setelah Orang 2 menambah pagination, user butuh tombol Newer/Older. | Tambahkan navigasi halaman sesuai data dari backend. | Integrasi fitur |
| 8 | Flash & error | Flash hanya kotak biru; 403/404/500 belum ada template | Pesan status tidak konsisten dan halaman error terlihat seperti aplikasi lain. | Styling flash + `templates/errors/403.html`, `404.html`, `500.html`. | UX |
| 9 | Form dan navigasi | Belum ada `autocomplete`, `aria-label`, fokus keyboard | Aksesibilitas rendah; pengguna keyboard/screen reader kesulitan. | Label/`sr-only`, `aria-label`, `:focus-visible`, kontras cukup, `prefers-reduced-motion`. | Aksesibilitas |
| 10 | `static/` | Belum ada JS | Backend membatasi 200/10.000 karakter, tapi user tidak tahu sisa karakternya. | File JS kecil untuk counter karakter; tanpa framework. | Fitur UI |

**Larangan Orang 3:**
- Jangan mengubah `flaskr/*.py`, nama field form, nama endpoint, atau logika auth/post.
- Jangan menghapus teks/link yang diuji (lihat Bagian 2 kontrak).
- Kalau butuh data baru dari backend, minta pemilik file Python; jangan ambil langsung dari database di template.

## 7.2 Langkah pengerjaan Orang 3

1. **PR 1 — fondasi UI**:
   - Tulis ulang `base.html` + `style.css`.
   - Layout: sidebar, feed, kolom kanan; responsif; dark mode.
   - Pastikan `pytest` masih lulus (teks `Log In`, `Register`, `by ... on ...`, `href="/1/update"` tetap ada).
2. **PR 2 — halaman auth & composer**:
   - Login/register, create/update.
   - Tambahkan `autocomplete` dan label.
3. **PR 3 — feed + empty state + flash**.
4. **PR 4 — integrasi**:
   - Hidden CSRF di semua form (setelah Orang 1 siap).
   - Tombol pagination (setelah Orang 2 siap).
   - Template error 403/404/500.
   - Counter karakter.
5. **Verifikasi manual** di desktop (≥1280px) dan mobile (≤390px), terang dan gelap.
6. Lampirkan screenshot sebelum/sesudah di PR.

## 7.3 Kriteria selesai Orang 3

- [ ] Layout rapi di desktop dan HP.
- [ ] Mode terang dan gelap berfungsi.
- [ ] Semua form punya label dan token CSRF.
- [ ] Feed menampilkan avatar, nama, `@username`, tanggal, isi multi-baris.
- [ ] Empty state, flash, dan halaman error tampil rapi.
- [ ] Navigasi bisa dipakai dengan keyboard.
- [ ] `pytest` lulus; teks/link yang diuji tidak hilang.

---

## 8. Alur Git & Pull Request (semua orang)

```bash
# 1. Ambil update terbaru
git checkout main
git pull

# 2. Buat branch
git checkout -b feature/auth-security   # sesuai peran

# 3. Kerjakan + test
pytest

# 4. Commit
git add .
git commit -m "refactor(auth): select only needed user columns"

# 5. Push
git push -u origin feature/auth-security

# 6. Buat PR
gh pr create --fill
```

Reviewer mengecek:
- `pytest` lulus.
- Tidak ada file milik orang lain yang ikut berubah tanpa izin.
- Kontrak form/endpoint tidak berubah.
- Tidak ada secret/DB lokal yang ikut ter-commit.
- Satu PR tidak mencampur refactor aman dengan perubahan perilaku.

Setelah disetujui:
```bash
gh pr merge --squash --delete-branch
```

Kalau `main` sudah berubah dan branch kamu konflik:
```bash
git fetch origin
git rebase origin/main
# selesaikan konflik, lalu
git rebase --continue
git push --force-with-lease
```

---

## 9. Definition of Done (berlaku untuk semua)

- [ ] `pytest` lulus semua.
- [ ] Tidak ada `SECRET_KEY="dev"` di jalur produksi.
- [ ] Semua POST punya proteksi CSRF.
- [ ] Register, login, logout, create, edit, delete berjalan normal.
- [ ] Feed tidak memuat semua data sekaligus.
- [ ] UI berfungsi di desktop dan mobile, terang dan gelap.
- [ ] Test lama yang mengecek teks/link tetap lulus.
- [ ] README berisi cara install dan run terbaru.
- [ ] PR sudah direview dan di-merge.

---

## 10. Skenario uji manual sebelum demo

| No | Langkah | Hasil yang diharapkan |
|---|---|---|
| 1 | Buka `/` tanpa login | Feed tampil, ada link Log In/Register |
| 2 | Register user baru | Redirect ke login, muncul pesan sukses |
| 3 | Login dengan password salah | Pesan generik, tidak menyebut username |
| 4 | Login benar | Redirect ke feed, nama user tampil |
| 5 | Buat post | Post muncul paling atas |
| 6 | Edit post sendiri | Perubahan tersimpan |
| 7 | Buka edit post orang lain | Halaman 403 |
| 8 | Hapus post sendiri | Post hilang, kembali ke feed |
| 9 | Logout | Session hilang, kembali ke feed anonymous |
| 10 | Akses `/create` tanpa login | Redirect ke login |
| 11 | Kirim form tanpa CSRF | Ditolak (400) |
| 12 | Buka `/post-tidak-ada` | Halaman 404 yang rapi |
| 13 | Buat > 50 post | Feed terbagi halaman |
| 14 | Buka di HP | Layout tidak rusak, navigasi bisa dipakai |

---

## 11. Pembagian demo/presentasi (opsional)

| Orang | Bagian yang dijelaskan |
|---|---|
| Orang 1 | Alur auth, session, CSRF, keamanan secret key |
| Orang 2 | Struktur database, CRUD, pagination, pengujian |
| Orang 3 | Keputusan desain UI, responsif, dark mode, aksesibilitas |

---

## 12. Kalau waktu mepet (prioritas)

Urutan yang paling penting:

1. Secret key + CSRF (keamanan dasar).
2. Foreign key + validasi input.
3. UI modern (layout + auth + feed).
4. Pagination + halaman error.
5. Rate limit, `next` redirect, counter karakter.
