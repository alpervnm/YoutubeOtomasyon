"""
Kullanıcı ayarlarını config.json dosyasında saklar ve okur.
Şifreler yerel makinede plaintext saklanır (şifreleme isteğe bağlı eklenebilir).
"""
import json
import os
import logging

logger = logging.getLogger(__name__)

SETTINGS_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config.json")

DEFAULT_SETTINGS = {
    "instagram": {
        "username": "",
        "password": "",
        "enabled": False,
    },
    "tiktok": {
        "username": "",
        "password": "",
        "enabled": False,
    },
    "downloader": {
        "cookies_browser": "chrome",   # chrome | edge | firefox
        "output_dir": "",              # boşsa config.py'deki DOWNLOAD_DIR kullanılır
        "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/bestvideo+bestaudio/best",
    },
}


def load_settings() -> dict:
    """config.json varsa yükler, yoksa varsayılanları döndürür."""
    if not os.path.exists(SETTINGS_FILE):
        return _deep_copy(DEFAULT_SETTINGS)
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        # Eksik anahtarları varsayılanlarla doldur
        merged = _deep_copy(DEFAULT_SETTINGS)
        _deep_merge(merged, data)
        return merged
    except Exception as e:
        logger.error(f"Ayarlar yüklenemedi: {e}")
        return _deep_copy(DEFAULT_SETTINGS)


def save_settings(settings: dict) -> bool:
    """Ayarları config.json dosyasına yazar."""
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(settings, f, ensure_ascii=False, indent=2)
        logger.info(f"Ayarlar kaydedildi → {SETTINGS_FILE}")
        return True
    except Exception as e:
        logger.error(f"Ayarlar kaydedilemedi: {e}")
        return False


def get(key_path: str, default=None):
    """
    Noktalı yol ile ayar değeri okur.
    Örnek: get("instagram.username") → "myuser"
    """
    settings = load_settings()
    keys = key_path.split(".")
    val = settings
    try:
        for k in keys:
            val = val[k]
        return val
    except (KeyError, TypeError):
        return default


# ── Yardımcı Fonksiyonlar ──────────────────────────────────────────────

def _deep_copy(d: dict) -> dict:
    import copy
    return copy.deepcopy(d)


def _deep_merge(base: dict, override: dict) -> None:
    """override'daki değerleri base'e recursive olarak yazar."""
    for k, v in override.items():
        if k in base and isinstance(base[k], dict) and isinstance(v, dict):
            _deep_merge(base[k], v)
        else:
            base[k] = v
