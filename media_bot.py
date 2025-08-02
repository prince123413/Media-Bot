import os
import yt_dlp
import instaloader
from telegram.ext import Updater, CommandHandler, MessageHandler, Filters

TOKEN = os.environ.get("BOT_TOKEN")  # Railway will store token as env var

def start(update, context):
    update.message.reply_text(
        "🎬 Send me any video link from YouTube, Instagram, TikTok, Facebook, or Twitter!"
    )

def download_media(update, context):
    url = update.message.text

    # YouTube / TikTok / Twitter / Facebook
    if any(x in url for x in ["youtube.com", "youtu.be", "tiktok.com", "twitter.com", "facebook.com", "fb.watch"]):
        update.message.reply_text("⏳ Downloading media...")
        try:
            ydl_opts = {'outtmpl': 'downloaded.%(ext)s'}
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                filename = ydl.prepare_filename(info)

            with open(filename, 'rb') as f:
                if filename.endswith((".mp4", ".mkv")):
                    update.message.reply_video(f)
                else:
                    update.message.reply_document(f)
            os.remove(filename)

        except Exception as e:
            update.message.reply_text(f"❌ Download failed: {e}")

    # Instagram
    elif "instagram.com" in url:
        update.message.reply_text("⏳ Downloading Instagram media...")
        try:
            L = instaloader.Instaloader()
            shortcode = url.split("/")[-2]
            post = instaloader.Post.from_shortcode(L.context, shortcode)
            L.download_post(post, target="insta")

            for file in os.listdir("insta"):
                if file.endswith(".jpg"):
                    with open(f"insta/{file}", 'rb') as f:
                        update.message.reply_photo(f)
                elif file.endswith(".mp4"):
                    with open(f"insta/{file}", 'rb') as f:
                        update.message.reply_video(f)
                os.remove(f"insta/{file}")
            os.rmdir("insta")

        except Exception as e:
            update.message.reply_text(f"❌ Instagram download failed: {e}")

    else:
        update.message.reply_text("❌ Unsupported link!")

updater = Updater(TOKEN, use_context=True)
dp = updater.dispatcher

dp.add_handler(CommandHandler("start", start))
dp.add_handler(MessageHandler(Filters.text & ~Filters.command, download_media))

updater.start_polling()
updater.idle()