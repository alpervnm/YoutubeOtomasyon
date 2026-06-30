"""
Uygulama genelinde kullanılan sabitler ve konfigürasyon değerleri.
"""
import os

# --- Klasör Ayarları ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DOWNLOAD_DIR = os.path.join(BASE_DIR, "indirilen_videolar")

# Klasör yoksa oluştur
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# --- Arayüz Renk Teması ---
APP_THEME = "dark"
COLOR_PRIMARY    = "#7C3AED"   # Mor - ana renk
COLOR_SECONDARY  = "#5B21B6"   # Koyu mor
COLOR_ACCENT     = "#A78BFA"   # Açık mor - vurgu
COLOR_BG         = "#0F0F1A"   # Arka plan (çok koyu lacivert)
COLOR_BG2        = "#1A1A2E"   # Hafif açık arka plan
COLOR_BG3        = "#16213E"   # Kart arka planı
COLOR_SUCCESS    = "#10B981"   # Yeşil
COLOR_ERROR      = "#EF4444"   # Kırmızı
COLOR_WARNING    = "#F59E0B"   # Sarı
COLOR_TEXT       = "#F1F5F9"   # Açık metin
COLOR_TEXT_MUTED = "#94A3B8"   # Soluk metin

# --- Platform Renkleri ---
PLATFORM_COLORS = {
    "YouTube": "#FF0000",
    "TikTok":  "#69C9D0",
    "Instagram": "#E1306C",
}

# --- Scraper Ayarları ---
DEFAULT_VIDEO_COUNT  = 10
MAX_VIDEO_COUNT      = 50
MIN_DELAY            = 1.5     # saniye
MAX_DELAY            = 3.5     # saniye

# --- yt-dlp Ayarları ---
YTDLP_FORMAT = "bestvideo[ext=mp4]+bestaudio[ext=m4a]/bestvideo+bestaudio/best"
YTDLP_MERGE_FORMAT = "mp4"

# --- User Agent ---
DEFAULT_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36"
)
