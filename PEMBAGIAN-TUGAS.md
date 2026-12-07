# Pembagian Tugas & Petunjuk Pengerjaan — Flaskr

Dokumen ini untuk tim **3 orang**:

- **Orang 1** — Auth & Keamanan
- **Orang 2** — Post, Database & Kualitas
- **Orang 3 (tambahan)** — Modernisasi UI/UX

Target akhir: aplikasi login + postingan yang aman, teruji, dan tampilannya modern (referensi X/Twitter).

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

## 3. Urutan pengerjaan (4 sesi)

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

## 4. Orang 1 — Auth & Keamanan

Estimasi: 6–8 jam.

### Tugas wajib

1. **Hapus secret key default `"dev"`** (`flaskr/__init__.py:11`).
   - Ambil dari environment:
     ```python
     SECRET_KEY=os.environ.get("SECRET_KEY")
     ```
   - Setelah config test diterapkan, kalau bukan testing dan key kosong/`"dev"`, hentikan aplikasi dengan pesan jelas.
   - Perbarui petunjuk run: `export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"`.
   - **Kriteria:** tanpa `SECRET_KEY`, `flask run` menolak jalan (kecuali testing); dengan key, login normal.

2. **Aktifkan CSRF** (`Flask-WTF`).
   - Tambah `flask-wtf` ke dependensi di `pyproject.toml`.
   - `CSRFProtect(app)` di `create_app`.
   - Semua POST tanpa token → **400**.
   - **Kriteria:** form tanpa hidden token ditolak; form dengan token berhasil.

3. **Logout harus POST + CSRF** (`flaskr/auth.py:112-116`).
   - Ubah route menjadi `methods=("POST",)`.
   - Ganti link logout di template menjadi form (koordinasi dengan Orang 3).
   - **Kriteria:** `GET /auth/logout` → **405**; logout lewat tombol → sukses.

4. **Pesan login generik** (`flaskr/auth.py:96-99`).
   - Ganti dua pesan menjadi satu: `Incorrect username or password.`
   - Sesuaikan `tests/test_auth.py`.
   - **Kriteria:** username tidak bisa ditebak dari pesan.

5. **Ambil field form dengan aman** (`flaskr/auth.py:54-55,88-89`).
   - `request.form.get("username", "")`, idem untuk password.
   - **Kriteria:** POST tanpa field → halaman validasi, bukan 400.

6. **Batas panjang input auth.**
   - Username maks. 32 karakter, password 8–128 karakter.
   - Tampilkan pesan error yang jelas.
   - **Kriteria:** username 1000 karakter ditolak dengan pesan, bukan error 500.

7. **Flag cookie session** (`flaskr/__init__.py`).
   - `SESSION_COOKIE_HTTPONLY = True`, `SESSION_COOKIE_SAMESITE = "Lax"`.
   - `SESSION_COOKIE_SECURE` aktif hanya saat produksi (mis. dari env).
   - **Kriteria:** cookie punya flag yang benar saat dijalankan.

8. **Test baru** (`tests/test_auth.py`, `tests/test_csrf.py`).
   - Login/register tanpa field.
   - Pesan login generik.
   - CSRF menolak POST tanpa token.
   - Logout GET ditolak.
   - **Kriteria:** semua test lulus; test CSRF benar-benar menguji penolakan.

### Refactor aman (boleh menyusul)

- `SELECT *` → `SELECT id, username` di `load_logged_in_user` (`auth.py:41-43`).
- Hapus route `/hello` + test-nya (`__init__.py:26-28`, `tests/test_factory.py:10-12`).
- Ganti `url_for('index')` → `url_for('blog.index')`, lalu hapus `add_url_rule("/", endpoint="index")` (`__init__.py:46`).
- Rename parameter `id` pada `get_post`? Itu file Orang 2 — minta Orang 2.

### Target tambahan (kalau waktu cukup)

- Rate limit login (mis. 10 percobaan/menit per IP+username).
- Simpan `next` URL saat redirect login, dengan validasi URL lokal agar tidak open redirect.

---

## 5. Orang 2 — Post, Database & Kualitas

Estimasi: 6–8 jam.

### Tugas wajib

1. **Aktifkan foreign key SQLite** (`flaskr/db.py:14-18`).
   - Setiap koneksi: `PRAGMA foreign_keys = ON`.
   - **Kriteria:** insert `author_id` yang tidak ada harus gagal; test menambahkan kasus ini.

2. **Tambah index** (`flaskr/schema.sql`).
   ```sql
   CREATE INDEX idx_post_created ON post (created DESC);
   CREATE INDEX idx_post_author ON post (author_id);
   ```
   - **Kriteria:** `init-db` membuat index; query feed tetap benar.

3. **Pagination feed** (`flaskr/blog.py:20-24`).
   - `LIMIT 50 OFFSET ?` memakai query `?page=`.
   - Validasi page: minimal 1, angka valid.
   - Kirim info halaman ke template; koordinasi dengan Orang 3 untuk tombol Newer/Older.
   - **Kriteria:** feed hanya menampilkan maksimal 50 post; halaman 2 menampilkan sisa.

4. **Field form aman + validasi terpusat** (`blog.py:65-66,92-94`).
   - `request.form.get("title", "")`, `request.form.get("body", "")`.
   - Satukan validasi create/update ke satu helper (mis. `validate_post(title, body)`).
   - Batas panjang: title 200, body 10.000.
   - **Kriteria:** POST tanpa field → 200 + pesan; create/update memakai aturan yang sama.

5. **Halaman error** (koordinasi dengan Orang 3).
   - `404`, `403`, `500` memakai template sendiri, bukan halaman default Werkzeug.
   - **Kriteria:** buka `/999/update` → halaman 404 yang rapi; post orang lain → 403.

6. **Test baru** (`tests/test_blog.py`, `tests/test_db.py`).
   - FK menolak author tidak valid.
   - Pagination (buat > 50 post, cek halaman 1 dan 2).
   - Field form hilang.
   - Validasi panjang.
   - Error 403/404.
   - **Kriteria:** semua lulus.

### Refactor aman (boleh menyusul)

- Rename `get_post(id)` → `get_post(post_id)` (`blog.py:28`).
- Hapus duplikasi blok create/update setelah helper validasi dibuat.
- Rapikan docstring yang dobel di `db.py:33-45`.

---

## 6. Orang 3 — Modernisasi UI/UX

Estimasi: 8–12 jam. **Tidak mengubah logika Python.**

### Referensi desain

X/Twitter: sidebar kiri, feed di tengah, kolom kanan, topbar sticky, tombol pil, avatar bulat, composer, dark mode.

### Tugas wajib

1. **Layout utama** (`templates/base.html`, `static/style.css`).
   - Sidebar: logo, navigasi Home, tombol Post, kartu akun/login.
   - Konten: topbar + feed; kolom kanan berisi kartu info.
   - Responsif: 3 kolom → sidebar ikon → bottom navigation di HP.
   - Tema terang/gelap otomatis (`prefers-color-scheme`).

2. **Halaman auth** (`templates/auth/login.html`, `register.html`).
   - Kartu terpusat, input dengan label, fokus jelas, tombol full-width.
   - Jangan hapus teks `Log In` / `Register` yang diuji.

3. **Feed** (`templates/blog/index.html`).
   - Avatar inisial, nama + `@username` + tanggal.
   - Judul + body multi-baris (`white-space: pre-line`).
   - Tombol Edit hanya untuk pemilik post, tetap `href="/1/update"`.
   - Empty state (belum ada post) dan flash message yang rapi.
   - **Wajib mempertahankan teks** `by <username> on YYYY-MM-DD` untuk test.

4. **Composer** (`create.html`, `update.html`).
   - Judul + body seperti compose X; tombol Cancel/Post.
   - Danger zone untuk Delete.
   - Tambahkan counter karakter (maks. title 200 / body 10.000) dengan JavaScript kecil, tanpa framework.

5. **CSRF + pagination di template.**
   - Tambahkan hidden `csrf_token` di semua form POST (koordinasi Orang 1).
   - Tambahkan tombol Newer/Older sesuai data pagination (koordinasi Orang 2).

6. **Halaman error** (`templates/errors/404.html`, `403.html`, `500.html`) setelah Orang 2 menyiapkan handler.

7. **Aksesibilitas & kualitas.**
   - Semua input punya `<label>` (boleh `sr-only`).
   - Fokus keyboard terlihat; kontras teks cukup.
   - `prefers-reduced-motion` dihormati.
   - Tanpa framework CSS/JS eksternal (cukup CSS + sedikit JS).

### Verifikasi wajib sebelum PR

```bash
pytest
flask --app flaskr run --debug
```

- Cek di lebar desktop (≥1280px) dan mobile (≤390px).
- Cek mode terang dan gelap.
- Cek alur: register → login → create → edit → delete → logout.
- Screenshot sebelum/sesudah untuk lampiran PR.

### Larangan

- Jangan mengubah nama field form, nama endpoint, atau logika Python.
- Jangan menghapus teks yang diuji.
- Jangan menambah dependensi frontend tanpa diskusi.

---

## 7. Alur Git & Pull Request (semua orang)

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
git commit -m "feat(auth): require SECRET_KEY and add CSRF protection"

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

## 8. Definition of Done (berlaku untuk semua)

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

## 9. Skenario uji manual sebelum demo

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

## 10. Pembagian demo/presentasi (opsional)

| Orang | Bagian yang dijelaskan |
|---|---|
| Orang 1 | Alur auth, session, CSRF, keamanan secret key |
| Orang 2 | Struktur database, CRUD, pagination, pengujian |
| Orang 3 | Keputusan desain UI, responsif, dark mode, aksesibilitas |

---

## 11. Kalau waktu mepet (prioritas)

Urutan yang paling penting:

1. Secret key + CSRF (keamanan dasar).
2. Foreign key + validasi input.
3. UI modern (layout + auth + feed).
4. Pagination + halaman error.
5. Rate limit, `next` redirect, counter karakter.
