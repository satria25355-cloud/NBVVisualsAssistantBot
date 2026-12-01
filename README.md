# NBV Telegram Bot — NO BOTHER VISUALS

Bot Telegram Python yang bisa dijalankan dari Android melalui GitHub + layanan hosting worker. GitHub menyimpan kode; GitHub Actions bukan hosting bot 24 jam.

## Status fitur secara jujur

| Fitur | Status build ini |
|---|---|
| Menu, /start, /help, /about | Aktif |
| Downloader YouTube/Instagram/TikTok | Integrasi `yt-dlp`; tergantung dukungan situs, hak akses, dan batas Telegram. Tidak melewati login/DRM/privasi. |
| Instagram Story | Tidak mengambil story privat/login-only. Menu memberi penjelasan batas akses. |
| TikTok publik | Melalui downloader bila `yt-dlp` masih mendukung tautan tersebut. |
| AI Assistant | Aktif jika `OPENAI_API_KEY` dan kuota tersedia. |
| AI Photo Editor | Belum aktif; perlu integrasi API gambar yang mendukung edit gambar. |
| Video Assistant | Penerimaan file/info dasar aktif; ringkasan otomatis belum aktif. Perlu API transkripsi/video. |
| YouTube Password Finder | Memeriksa teks deskripsi untuk password yang disebut jelas. Belum memindai isi subtitle/video visual dan tidak menebak. |
| File Manager | Menerima media/file dan menampilkan info dasar; belum ada penyimpanan awan/pengelompokan permanen. |

Fitur yang belum aktif sengaja tidak dipasarkan sebagai sudah berfungsi.

## Persiapan lewat HP Android

1. Buat bot di Telegram melalui **@BotFather**: kirim `/newbot`, ikuti instruksi nama dan username, lalu salin token. Jangan bagikan token.
2. Buat akun GitHub dan repository baru bernama `nbv-telegram-bot` (Public atau Private).
3. Upload semua isi ZIP ini ke repository. Di aplikasi/browser GitHub: buka repo → Add file → Upload files → pilih file hasil ekstrak. Bisa juga gunakan GitHub web di Chrome dengan mode desktop bila perlu.
4. Buat akun hosting yang mendukung **Background Worker** (contoh: Render). Hubungkan repository GitHub.
5. Buat layanan Worker dari repo, atau gunakan konfigurasi `render.yaml`.
6. Tambahkan Environment Variables:
   - `BOT_TOKEN` = token dari BotFather
   - `OPENAI_API_KEY` = opsional; hanya jika AI Assistant ingin digunakan
   - `OPENAI_MODEL` = `gpt-4.1-mini`
   - `MAX_DOWNLOAD_MB` = `45`
7. Deploy. Lihat Logs; pesan `NBV bot starting` berarti proses bot mulai berjalan.
8. Buka bot Telegram, tekan Start atau kirim `/start`.

## Mengatur token dengan aman

- Jangan pernah menaruh token langsung di `bot.py`, README, atau repository.
- Jangan upload file `.env`; gunakan Environment Variables pada hosting.
- Jika token terlanjur terpublikasi, segera reset melalui @BotFather (`/revoke`) lalu ganti nilai `BOT_TOKEN` di hosting.
- Jangan mengirim password akun pribadi kepada bot.

## Menjalankan lokal dari Android (opsional)

Bisa memakai Termux dari sumber resminya. Ini opsional dan tidak cocok untuk bot 24 jam karena Android dapat menghentikan proses latar belakang.
```bash
pkg update && pkg install python git ffmpeg -y
git clone https://github.com/USERNAME/nbv-telegram-bot.git
cd nbv-telegram-bot
pip install -r requirements.txt
cp .env.example .env
nano .env
python bot.py
```
Isi `BOT_TOKEN` di `.env`. Jangan commit `.env`.

## API dan biaya

- Telegram Bot API: gratis, dengan batas ukuran dan rate limit Telegram.
- `yt-dlp`: perangkat lunak gratis/open-source; dukungan situs dapat berubah. Hormati hak cipta, ketentuan platform, dan izin pemilik.
- OpenAI API: membutuhkan API key dan penagihan/kuota terpisah dari langganan ChatGPT. Jika tidak ingin biaya, biarkan `OPENAI_API_KEY` kosong; AI Assistant tidak akan aktif.
- Edit gambar: perlu integrasi model gambar/API edit yang kompatibel; belum termasuk agar tidak mengklaim fitur palsu.
- Video transcription/analysis: perlu layanan tambahan (misalnya layanan speech-to-text/video) dan kemungkinan biaya.

## Pengujian yang dilakukan

- Pemeriksaan sintaks Python (`py_compile`) pada semua file `.py`.
- Pemeriksaan struktur berkas dan import modul lokal.
- Tes end-to-end Telegram dan unduhan live tidak dapat dijamin tanpa token bot, hosting, API key, dan tautan uji. Situs sosial dapat mengubah proteksi/format kapan saja.

## Troubleshooting

- `BOT_TOKEN belum diatur`: tambahkan Environment Variable `BOT_TOKEN`.
- Bot tidak merespons: cek Logs, pastikan hanya ada satu instance polling aktif.
- Downloader gagal: update `yt-dlp`, coba tautan publik lain, cek apakah situs mengubah sistemnya.
- AI gagal: periksa API key, saldo/kuota, model yang tersedia, dan billing API.
- File terlalu besar: kecilkan `MAX_DOWNLOAD_MB`; batas aktual Telegram dan hosting tetap berlaku.

## Struktur

```text
bot.py
config.py
services/
  __init__.py
  ai.py
  downloader.py
  files.py
  youtube_password.py
requirements.txt
runtime.txt
Procfile
render.yaml
.env.example
.gitignore
README.md
```
