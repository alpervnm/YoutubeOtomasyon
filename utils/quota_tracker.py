"""
YouTube API Kota Takipçisi — Günlük kullanımı yerel olarak izler.
Her gün gece yarısı otomatik sıfırlanır.
"""
import json
import logging
import os
from datetime import date

logger = logging.getLogger(__name__)

QUOTA_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "quota_log.json")

# YouTube Data API v3 birim maliyetleri
COST_UPLOAD  = 1600   # video.insert
COST_SEARCH  = 100    # search.list
COST_CHANNEL = 1      # channels.list
DAILY_LIMIT  = 10_000 # ücretsiz günlük kota


def _load() -> dict:
    today = str(date.today())
    if os.path.exists(QUOTA_FILE):
        try:
            with open(QUOTA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if data.get("date") == today:
                return data
        except Exception:
            pass
    # Yeni gün → sıfırla
    return {"date": today, "used": 0, "uploads": 0, "searches": 0}


def _save(data: dict):
    try:
        with open(QUOTA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.warning(f"Kota kaydedilemedi: {e}")


def record_upload():
    """Bir video yüklemesi kaydeder."""
    data = _load()
    data["used"]    += COST_UPLOAD
    data["uploads"] += 1
    _save(data)


def record_search():
    """Bir API araması kaydeder."""
    data = _load()
    data["used"]    += COST_SEARCH
    data["searches"] += 1
    _save(data)


def record_channel_check():
    """Kanal bilgisi sorgusu kaydeder."""
    data = _load()
    data["used"] += COST_CHANNEL
    _save(data)


def get_status() -> dict:
    """
    Güncel kota durumunu döndürür.

    Returns:
        {
            "used":      int,   # Harcanan birim
            "remaining": int,   # Kalan birim
            "limit":     int,   # Günlük limit
            "percent":   float, # Kullanım yüzdesi (0-100)
            "uploads":   int,   # Yüklenen video sayısı (bugün)
            "searches":  int,   # Yapılan arama sayısı (bugün)
            "uploads_left": int # Kaç video daha yüklenebilir
        }
    """
    data      = _load()
    used      = data.get("used", 0)
    remaining = max(0, DAILY_LIMIT - used)
    percent   = min(100.0, used / DAILY_LIMIT * 100)
    uploads_left = remaining // COST_UPLOAD

    return {
        "used":         used,
        "remaining":    remaining,
        "limit":        DAILY_LIMIT,
        "percent":      percent,
        "uploads":      data.get("uploads", 0),
        "searches":     data.get("searches", 0),
        "uploads_left": uploads_left,
    }
