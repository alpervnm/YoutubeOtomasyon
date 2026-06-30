"""
Video İndirici — cookies-from-browser + gelişmiş hata yönetimi
"""
import logging
import os
import shutil
import sys
from typing import Callable
import yt_dlp
from config import DOWNLOAD_DIR
from utils.settings_manager import load_settings

logger = logging.getLogger(__name__)


def _find_ffmpeg() -> str | None:
    """
    ffmpeg yürütülebilir dosyasını bulur.
    Winget, Chocolatey, Scoop ve manual kurulum yollarını da kontrol eder.
    """
    # 1) Standart PATH kontrolü
    found = shutil.which("ffmpeg")
    if found:
        return found

    # 2) Bilinen Windows kurulum yolları
    username = os.environ.get("USERNAME", "")
    extra_paths = [
        r"C:\ffmpeg\bin\ffmpeg.exe",
        r"C:\Program Files\ffmpeg\bin\ffmpeg.exe",
        r"C:\Program Files (x86)\ffmpeg\bin\ffmpeg.exe",
        os.path.expanduser(r"~\ffmpeg\bin\ffmpeg.exe"),
        os.path.expanduser(r"~\scoop\shims\ffmpeg.exe"),
        # winget Gyan.FFmpeg tam yolu
        rf"C:\Users\{username}\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.1.1-full_build\bin\ffmpeg.exe",
        rf"C:\Users\{username}\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe",
    ]

    # 3) WinGet Packages altında dinamik arama (versiyon değişirse de bulur)
    winget_base = rf"C:\Users\{username}\AppData\Local\Microsoft\WinGet\Packages"
    if os.path.isdir(winget_base):
        for pkg_dir in os.listdir(winget_base):
            if "ffmpeg" in pkg_dir.lower() or "Gyan.FFmpeg" in pkg_dir:
                candidate = os.path.join(winget_base, pkg_dir)
                for root, _, files in os.walk(candidate):
                    if "ffmpeg.exe" in files:
                        full = os.path.join(root, "ffmpeg.exe")
                        extra_paths.insert(0, full)
                        break
    for path in extra_paths:
        if os.path.isfile(path):
            logger.info(f"FFmpeg bulundu: {path}")
            return path

    return None


class VideoDownloader:
    def __init__(
        self,
        progress_callback: Callable[[dict], None] | None = None,
        log_callback: Callable[[str], None] | None = None,
        output_dir: str = DOWNLOAD_DIR,
    ):
        self.progress_callback = progress_callback
        self.log_callback = log_callback
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

        # FFmpeg yolunu bir kez bul, tüm indirmelerde kullan
        self._ffmpeg_path = _find_ffmpeg()
        if self._ffmpeg_path:
            logger.info(f"FFmpeg aktif: {self._ffmpeg_path}")
        else:
            logger.warning("FFmpeg bulunamadı — tek-akış mod kullanılacak")

    def _log(self, msg: str) -> None:
        logger.info(msg)
        if self.log_callback:
            self.log_callback(msg)

    def _yt_hook(self, d: dict) -> None:
        if self.progress_callback:
            self.progress_callback(d)
        status = d.get("status", "")
        if status == "finished":
            self._log(f"✅ Tamamlandı: {os.path.basename(d.get('filename', ''))}")
        elif status == "error":
            self._log(f"❌ İndirme hatası: {d.get('filename', '')}")

    def _build_opts(self, platform: str, use_cookies: bool = False) -> dict:
        has_ffmpeg = bool(self._ffmpeg_path)

        if has_ffmpeg:
            fmt = "bestvideo[ext=mp4]+bestaudio[ext=m4a]/bestvideo+bestaudio/best"
        else:
            fmt = "best[ext=mp4]/best"
            self._log("⚠️ FFmpeg bulunamadı — tek-akış format kullanılıyor.")

        opts: dict = {
            "format": fmt,
            "merge_output_format": "mp4",
            "outtmpl": os.path.join(
                self.output_dir, "%(uploader)s - %(title).80s.%(ext)s"
            ),
            "quiet": True,
            "no_warnings": False,
            "noplaylist": True,
            "progress_hooks": [self._yt_hook],
            "retries": 5,
            "fragment_retries": 5,
            "socket_timeout": 30,
            "http_headers": {
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/124.0.0.0 Safari/537.36"
                )
            },
        }

        # FFmpeg yolu varsa açıkça belirt
        if self._ffmpeg_path:
            ffmpeg_dir = os.path.dirname(self._ffmpeg_path)
            opts["ffmpeg_location"] = ffmpeg_dir

        # Çerez entegrasyonu — sadece istenirse ve YouTube değilse
        if use_cookies and platform != "YouTube":
            settings = load_settings()
            browser = settings.get("downloader", {}).get("cookies_browser", "chrome")
            try:
                opts["cookiesfrombrowser"] = (browser,)
                self._log(f"🍪 Çerezler '{browser}' tarayıcısından alınıyor...")
            except Exception:
                pass

        # Platform özel ayarlar
        if platform == "Instagram":
            opts["format"] = "best[ext=mp4]/best"
        elif platform == "TikTok":
            opts["extractor_args"] = {"tiktok": {"app_version": "latest"}}

        return opts

    def download_one(self, video: dict) -> bool:
        url = video.get("url", "")
        platform = video.get("platform", "")
        title = video.get("title", "video")[:60]

        if not url:
            self._log("❌ HATA: Geçersiz URL — atlanıyor.")
            return False

        self._log(f"⬇️  İndiriliyor [{platform}]: {title}")

        # YouTube public videolar için çerez gerekmez → direkt dene
        # TikTok/Instagram için çerez ile dene
        use_cookies = platform in ("TikTok", "Instagram")

        try:
            opts = self._build_opts(platform, use_cookies=use_cookies)
            with yt_dlp.YoutubeDL(opts) as ydl:
                ydl.download([url])
            return True

        except yt_dlp.utils.DownloadError as e:
            err = str(e)

            # Çerez hatası → çereksiz tekrar dene
            if "cookie" in err.lower() or "could not copy" in err.lower():
                self._log("⚠️ Çerez hatası — çereksiz mod deneniyor...")
                return self._retry_without_cookies(url, platform)
            elif "ffmpeg" in err.lower():
                self._log("❌ HATA: FFmpeg bulunamadı. Kurulum: winget install ffmpeg")
            elif "private" in err.lower() or "login" in err.lower():
                self._log("❌ HATA: Bu video giriş gerektiriyor.")
            elif "404" in err or "not found" in err.lower():
                self._log("❌ HATA: Link kırık veya video silinmiş.")
            elif "network" in err.lower() or "connection" in err.lower():
                self._log("❌ HATA: İnternet bağlantısı kesildi.")
            else:
                self._log(f"❌ İndirme hatası: {err[:200]}")

            logger.error(f"DownloadError [{platform}]: {err}")
            return False

        except Exception as e:
            self._log(f"❌ Beklenmeyen hata [{platform}]: {e}")
            logger.exception("VideoDownloader beklenmeyen hata")
            return False

    def _retry_without_cookies(self, url: str, platform: str) -> bool:
        """Çerez olmadan yeniden dener."""
        self._log("🔄 Çereksiz mod deneniyor...")
        try:
            opts = self._build_opts(platform, use_cookies=False)
            with yt_dlp.YoutubeDL(opts) as ydl:
                ydl.download([url])
            return True
        except Exception as e:
            self._log(f"❌ Çereksiz mod da başarısız: {e}")
            return False

    def download_all(
        self,
        videos: list[dict],
        on_video_start: Callable | None = None,
        on_video_done: Callable | None = None,
    ) -> tuple[int, int]:
        total = len(videos)
        success = fail = 0
        self._log(f"📦 {total} video indirme kuyruğuna alındı → {self.output_dir}")

        # FFmpeg durumunu kullanıcıya bildir
        if self._ffmpeg_path:
            self._log(f"✅ FFmpeg aktif: {self._ffmpeg_path}")
        else:
            self._log("⚠️ FFmpeg bulunamadı. En yüksek kalite için: winget install ffmpeg")

        for idx, video in enumerate(videos, 1):
            if on_video_start:
                on_video_start(idx, total, video)
            ok = self.download_one(video)
            success += ok
            fail += not ok
            if on_video_done:
                on_video_done(idx, total, video, ok)

        self._log(
            f"🎉 Tamamlandı: {success} başarılı, {fail} başarısız — {self.output_dir}"
        )
        return success, fail
