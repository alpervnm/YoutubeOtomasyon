"""
Yardımcı fonksiyonlar: URL doğrulama, zaman gecikmesi, platform tespiti vb.
"""
import re
import time
import random
import logging
from config import MIN_DELAY, MAX_DELAY

# Loglama
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


def random_sleep(min_s: float = MIN_DELAY, max_s: float = MAX_DELAY) -> None:
    """Bot tespitini önlemek için rastgele bekleme."""
    delay = random.uniform(min_s, max_s)
    logger.debug(f"Bekleniyor: {delay:.2f}s")
    time.sleep(delay)


def detect_platform(url: str) -> str | None:
    """URL'den platform adını tespit eder."""
    patterns = {
        "YouTube":  r"(youtube\.com|youtu\.be)",
        "TikTok":   r"tiktok\.com",
        "Instagram": r"instagram\.com",
    }
    for platform, pattern in patterns.items():
        if re.search(pattern, url, re.IGNORECASE):
            return platform
    return None


def is_valid_url(url: str) -> bool:
    """Basit URL geçerlilik kontrolü."""
    url_pattern = re.compile(
        r"^https?://"
        r"(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|"
        r"localhost|\d{1,3}(?:\.\d{1,3}){3})"
        r"(?::\d+)?"
        r"(?:/?|[/?]\S+)$",
        re.IGNORECASE,
    )
    return bool(url_pattern.match(url))


def sanitize_filename(name: str) -> str:
    """Dosya adında geçersiz karakterleri temizler."""
    return re.sub(r'[\\/:*?"<>|]', "_", name)


def format_duration(seconds: float) -> str:
    """Saniyeyi okunabilir süreye çevirir."""
    if seconds < 60:
        return f"{int(seconds)}s"
    m, s = divmod(int(seconds), 60)
    return f"{m}dk {s}s"


def truncate_url(url: str, max_len: int = 70) -> str:
    """Çok uzun URL'leri listede göstermek için kısaltır."""
    return url if len(url) <= max_len else url[:max_len - 3] + "..."
