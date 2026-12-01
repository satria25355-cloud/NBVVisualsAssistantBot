import logging
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters
from config import TOKEN, MAX_DOWNLOAD_MB
from services.downloader import download_media
from services.ai import ask_ai, edit_image, summarize_video
from services.youtube_password import find_public_password
from services.files import safe_file_info

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("nbv")

MENU = [
    [InlineKeyboardButton("⬇️ Downloader", callback_data="downloader"),
     InlineKeyboardButton("📱 Story Downloader", callback_data="story")],
    [InlineKeyboardButton("🖼️ AI Photo Editor", callback_data="photo"),
     InlineKeyboardButton("🎬 Video Assistant", callback_data="video")],
    [InlineKeyboardButton("🔎 YouTube Password Finder", callback_data="password")],
    [InlineKeyboardButton("🗂️ File Manager", callback_data="files"),
     InlineKeyboardButton("🤖 AI Assistant", callback_data="assistant")],
    [InlineKeyboardButton("❔ Bantuan", callback_data="help"),
     InlineKeyboardButton("ℹ️ Tentang NBV", callback_data="about")]
]
HELP_TEXT = (
    "Kirim tautan YouTube/Instagram/TikTok publik untuk mencoba mengunduh media yang memang boleh diakses.\\n\\n"
    "Perintah: /start /help /about\\n"
    "• Downloader: kirim tautan media.\\n"
    "• AI Assistant: kirim pertanyaan teks. Memerlukan OPENAI_API_KEY.\\n"
    "• AI Photo Editor: kirim foto dengan caption instruksi. Memerlukan OPENAI_API_KEY dan dukungan model gambar pada akun API.\\n"
    "• Video Assistant: kirim video sebagai dokumen/video dengan caption pertanyaan. Analisis dasar/transkripsi opsional; saat ini ringkasan AI memerlukan API dan ekstraksi audio lokal.\\n"
    "• Password Finder: kirim tautan YouTube; hanya memeriksa deskripsi dan subtitle publik, tidak menebak.\\n"
    "• Story: tidak dapat mengakses story privat atau melewati login/privasi. Gunakan tautan publik yang dapat diakses secara sah.\\n\\n"
    "Jangan kirim kata sandi akun, token, atau dokumen pribadi."
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "✨ Selamat datang di NBV — NO BOTHER VISUALS\\nPilih fitur dari menu atau kirim perintah dengan bahasa sehari-hari.",
        reply_markup=InlineKeyboardMarkup(MENU)
    )

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(HELP_TEXT, reply_markup=InlineKeyboardMarkup(MENU))

async def about(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("NBV (NO BOTHER VISUALS) adalah bot multifungsi modular. Fitur eksternal bergantung pada API, akses platform, dan batas layanan.")

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    tips = {
        "downloader": "Kirim tautan publik YouTube, Instagram, atau TikTok yang boleh Anda unduh.",
        "story": "Story Instagram tidak dapat diambil dari akun privat atau dengan melewati login. Kirim tautan konten publik yang memang bisa diakses.",
        "photo": "Kirim foto dengan caption instruksi edit. Memerlukan OPENAI_API_KEY dan API gambar yang mendukung edit.",
        "video": "Kirim video (ukuran mengikuti batas Telegram) dengan caption, misalnya: ringkas video ini. Fitur analisis penuh membutuhkan API video/transkripsi tambahan.",
        "password": "Kirim tautan YouTube. Bot memeriksa deskripsi dan subtitle publik untuk password ZIP yang disebutkan secara eksplisit.",
        "files": "Kirim dokumen, foto, video, atau ZIP. Bot akan menampilkan info file dan dapat meneruskan file yang Anda kirim.",
        "assistant": "Kirim pertanyaan atau instruksi dalam bahasa Indonesia.",
        "help": HELP_TEXT,
        "about": "NBV — NO BOTHER VISUALS. Bot modular Python untuk Telegram."
    }
    await q.message.reply_text(tips.get(q.data, HELP_TEXT))

async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    text = msg.text or ""
    low = text.lower()
    if any(x in low for x in ("password", "kata sandi", "sandi zip")) and ("youtu" in low):
        url = next((w for w in text.split() if w.startswith("http")), "")
        if not url:
            await msg.reply_text("Kirim tautan YouTube yang ingin diperiksa.")
            return
        status = await msg.reply_text("🔎 Memeriksa deskripsi dan subtitle publik…")
        result = await find_public_password(url)
        await status.edit_text(result)
        return
    if text.startswith("http://") or text.startswith("https://"):
        status = await msg.reply_text("⏳ Memeriksa tautan dan mencoba mengunduh…")
        path, note = await download_media(text)
        if path:
            try:
                size = os.path.getsize(path)
                if size > MAX_DOWNLOAD_MB * 1024 * 1024:
                    await status.edit_text(f"File ditemukan tetapi ukurannya {size/1024/1024:.1f} MB, melewati batas konfigurasi {MAX_DOWNLOAD_MB} MB.")
                else:
                    with open(path, "rb") as f:
                        await msg.reply_document(f, caption="✅ Selesai diunduh oleh NBV.")
                    await status.delete()
            finally:
                try: os.remove(path)
                except OSError: pass
        else:
            await status.edit_text("❌ " + note)
        return
    if not os.environ.get("OPENAI_API_KEY"):
        await msg.reply_text("AI Assistant belum diaktifkan. Tambahkan OPENAI_API_KEY di Environment Variables hosting, atau gunakan /help.")
        return
    status = await msg.reply_text("🤖 NBV sedang memproses…")
    try:
        answer = await ask_ai(text)
        await status.edit_text(answer[:4000])
    except Exception as e:
        log.exception("AI error")
        await status.edit_text("Gagal memproses permintaan AI. Periksa API key, kuota, dan log hosting.")

async def media_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    media = msg.document or msg.video or msg.photo[-1]
    file = await context.bot.get_file(media.file_id)
    name = getattr(media, "file_name", None) or f"telegram_{media.file_unique_id}"
    size = getattr(media, "file_size", 0) or 0
    if size > MAX_DOWNLOAD_MB * 1024 * 1024:
        await msg.reply_text(f"File terlalu besar untuk batas NBV ({MAX_DOWNLOAD_MB} MB).")
        return
    caption = msg.caption or ""
    if msg.photo and caption:
        await msg.reply_text("🖼️ Fitur edit foto menerima foto + caption, tetapi endpoint edit gambar belum diaktifkan pada build dasar. Tambahkan konfigurasi API gambar yang sesuai.")
        return
    if msg.video and caption.lower().startswith(("ringkas", "summarize", "analisis")):
        await msg.reply_text("🎬 Video diterima. Analisis video penuh belum diaktifkan; perlu layanan transkripsi/video API tambahan. Anda dapat mengirim tautan atau menambahkan integrasi sesuai README.")
        return
    info = f"📁 File diterima\\nNama: {name}\\nUkuran: {size/1024/1024:.2f} MB\\nJenis: {getattr(media, 'mime_type', 'tidak diketahui')}"
    await msg.reply_text(info)

async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    log.exception("Unhandled exception", exc_info=context.error)

def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN belum diatur. Baca README.md.")
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("about", about))
    app.add_handler(CallbackQueryHandler(buttons))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_handler))
    app.add_handler(MessageHandler(filters.Document.ALL | filters.VIDEO | filters.PHOTO, media_handler))
    app.add_error_handler(error_handler)
    log.info("NBV bot starting")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
