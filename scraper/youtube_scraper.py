"""
YouTube Shorts Scraper — Sadece Shorts (<= 65 saniye) filtreler
"""
import logging
from typing import Callable
import yt_dlp
from scraper.base_scraper import BaseScraper
from utils.helpers import random_sleep
from utils import quota_tracker

logger = logging.getLogger(__name__)


class YouTubeScraper(BaseScraper):
    PLATFORM = "YouTube"

    def __init__(self, progress_callback: Callable | None = None):
        super().__init__(progress_callback)

    def search(self, query: str, count: int) -> list[dict]:
        self._emit(f"[YouTube] '{query}' için Shorts aranıyor...")
        results: list[dict] = []

        # Daha fazla al, Shorts filtrele (çarpan yüksek tutuldu)
        fetch_count = min(count * 10, 200)

        ydl_opts = {
            "quiet": True,
            "no_warnings": True,
            "extract_flat": True,
            "playlist_items": f"1-{fetch_count}",
        }

        # #shorts keyword'ü sonucu kısıtlıyor — sadece terim + shorts kelimesini kullan
        search_query = f"ytsearch{fetch_count}:{query} shorts"

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(search_query, download=False)

            if not info or "entries" not in info:
                self._emit("[YouTube] Sonuç bulunamadı.")
                return []

            entries = [e for e in info["entries"] if e]
            self._emit(f"[YouTube] {len(entries)} sonuç taranıyor, Shorts filtreleniyor...")

            for entry in entries:
                video_id = entry.get("id", "")
                if not video_id:
                    continue

                duration = entry.get("duration") or 0
                title = entry.get("title", "Başlık Yok")

                # Shorts filtresi: 65 saniye ve altı
                # duration=0 → extract_flat'ta bilinmiyor, URL ile kontrol et
                is_short = (duration == 0) or (0 < duration <= 65)

                if not is_short:
                    continue

                # Thumbnail
                thumbnails = entry.get("thumbnails") or []
                thumbnail = ""
                if thumbnails:
                    thumbnail = thumbnails[-1].get("url", "") if isinstance(thumbnails[-1], dict) else ""
                if not thumbnail:
                    thumbnail = entry.get("thumbnail", "")

                results.append({
                    "url":       f"https://www.youtube.com/shorts/{video_id}",
                    "watch_url": f"https://www.youtube.com/shorts/{video_id}",
                    "title":     title,
                    "platform":  self.PLATFORM,
                    "thumbnail": thumbnail,
                    "duration":  duration,
                    "video_id":  video_id,
                })

                random_sleep(0.1, 0.3)

                if len(results) >= count:
                    break

            self._emit(f"[YouTube] {len(results)} Shorts bulundu.")
            quota_tracker.record_search()

        except yt_dlp.utils.DownloadError as e:
            self._emit(f"[YouTube] İndirme hatası: {e}")
        except Exception as e:
            self._emit(f"[YouTube] Beklenmeyen hata: {e}")
            logger.exception("YouTube scraper hatası")

        return results[:count]
