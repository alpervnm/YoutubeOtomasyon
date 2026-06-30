"""
YouTube Data API v3 ile video yükleme modülü.
OAuth2 token'ı token.json dosyasında saklar — ikinci girişte otomatik.
"""
import logging
import os
from typing import Callable
from utils import quota_tracker

logger = logging.getLogger(__name__)

# Sabitler
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLIENT_SECRETS = os.path.join(BASE_DIR, "client_secrets.json")
TOKEN_FILE = os.path.join(BASE_DIR, "token.json")

SCOPES = ["https://www.googleapis.com/auth/youtube.upload",
          "https://www.googleapis.com/auth/youtube.readonly"]

CATEGORIES = {
    "Film & Animasyon": "1",
    "Arabalar & Araçlar": "2",
    "Müzik": "10",
    "Evcil Hayvanlar": "15",
    "Spor": "17",
    "Kısa Videolar": "22",
    "Seyahat & Etkinlikler": "19",
    "Oyun": "20",
    "Video Blog": "21",
    "Eğlence": "24",
    "Haberler & Politika": "25",
    "Nasıl Yapılır": "26",
    "Eğitim": "27",
    "Bilim & Teknoloji": "28",
}

PRIVACY = ["public", "unlisted", "private"]


class YouTubeUploader:
    """YouTube Data API v3 tabanlı video yükleyici."""

    def __init__(self, log_callback: Callable[[str], None] | None = None):
        self.log_callback = log_callback
        self._youtube = None

    def _log(self, msg: str):
        logger.info(msg)
        if self.log_callback:
            self.log_callback(msg)

    # ──────────────────────────────────────────
    # Auth
    # ──────────────────────────────────────────
    def authenticate(self) -> bool:
        """
        OAuth2 akışını başlatır.
        - token.json varsa → otomatik giriş
        - token.json yoksa → tarayıcıda Google giriş ekranı açılır
        """
        try:
            from google.oauth2.credentials import Credentials
            from google_auth_oauthlib.flow import InstalledAppFlow
            from google.auth.transport.requests import Request
            from googleapiclient.discovery import build

            if not os.path.exists(CLIENT_SECRETS):
                self._log(
                    "❌ client_secrets.json bulunamadı!\n"
                    f"   Beklenen konum: {CLIENT_SECRETS}\n"
                    "   Google Cloud Console'dan indirip proje klasörüne koyun."
                )
                return False

            creds = None

            # Kayıtlı token var mı?
            if os.path.exists(TOKEN_FILE):
                creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

            # Token geçersiz veya yok → yeni giriş
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    self._log("🔄 Token yenileniyor...")
                    creds.refresh(Request())
                else:
                    self._log("🌐 Tarayıcıda Google girişi açılıyor...")
                    flow = InstalledAppFlow.from_client_secrets_file(
                        CLIENT_SECRETS, SCOPES
                    )
                    creds = flow.run_local_server(port=0, open_browser=True)

                # Token'ı kaydet
                with open(TOKEN_FILE, "w") as f:
                    f.write(creds.to_json())
                self._log("✅ Token kaydedildi.")

            self._youtube = build("youtube", "v3", credentials=creds)
            self._log("✅ YouTube hesabına bağlanıldı.")
            quota_tracker.record_channel_check()
            return True

        except Exception as e:
            self._log(f"❌ Kimlik doğrulama hatası: {e}")
            logger.exception("YouTube auth hatası")
            return False

    def get_channel_info(self) -> dict:
        """Bağlı kanalın adını ve ID'sini döndürür."""
        if not self._youtube:
            return {}
        try:
            resp = self._youtube.channels().list(part="snippet", mine=True).execute()
            quota_tracker.record_channel_check()
            items = resp.get("items", [])
            if items:
                snippet = items[0]["snippet"]
                return {
                    "id": items[0]["id"],
                    "title": snippet.get("title", ""),
                    "thumbnail": snippet.get("thumbnails", {})
                                        .get("default", {}).get("url", ""),
                }
        except Exception as e:
            self._log(f"⚠️ Kanal bilgisi alınamadı: {e}")
        return {}

    def disconnect(self):
        """token.json silerek bağlantıyı keser."""
        if os.path.exists(TOKEN_FILE):
            os.remove(TOKEN_FILE)
            self._log("🔌 Bağlantı kesildi (token silindi).")
        self._youtube = None

    # ──────────────────────────────────────────
    # Upload
    # ──────────────────────────────────────────
    def upload_video(
        self,
        file_path: str,
        title: str,
        description: str = "",
        tags: list[str] | None = None,
        category_id: str = "22",
        privacy: str = "public",
        publish_at: str | None = None, # format: "YYYY-MM-DDTHH:MM:SSZ" (UTC ISO 8601)
        progress_callback: Callable[[int, int], None] | None = None,
    ) -> dict:
        """
        Tek video yükler.

        Args:
            file_path:         Yüklenecek MP4 dosyasının tam yolu.
            title:             Video başlığı (max 100 karakter).
            description:       Video açıklaması.
            tags:              Etiket listesi.
            category_id:       YouTube kategori ID'si.
            privacy:           'public' | 'unlisted' | 'private'
            publish_at:        ISO 8601 formatında planlanmış paylaşım zamanı (örn. "2026-07-01T12:00:00Z").
            progress_callback: (yüklenen_byte, toplam_byte) çağrılır.

        Returns:
            {"video_id": str, "url": str, "title": str} veya {"error": str}
        """
        if not self._youtube:
            return {"error": "Önce hesaba bağlanın."}

        if not os.path.exists(file_path):
            return {"error": f"Dosya bulunamadı: {file_path}"}

        try:
            from googleapiclient.http import MediaFileUpload
            from googleapiclient.errors import HttpError

            title = title[:100]
            
            # Zamanlama varsa gizlilik mutlaka private olmalı, ve publishAt eklenmeli
            status_body = {
                "privacyStatus": privacy,
                "selfDeclaredMadeForKids": False,
            }
            
            if publish_at:
                # Planlanmış video YouTube kuralları gereği private yüklenmeli
                status_body["privacyStatus"] = "private"
                status_body["publishAt"] = publish_at
                self._log(f"⏰ Planlanmış zaman: {publish_at}")

            body = {
                "snippet": {
                    "title": title,
                    "description": description,
                    "tags": tags or [],
                    "categoryId": category_id,
                },
                "status": status_body,
            }

            total_size = os.path.getsize(file_path)
            self._log(f"⬆️  Yükleniyor: {os.path.basename(file_path)} ({total_size // 1024 // 1024} MB)")

            media = MediaFileUpload(
                file_path,
                mimetype="video/mp4",
                resumable=True,
                chunksize=1024 * 1024,  # 1 MB chunk
            )

            request = self._youtube.videos().insert(
                part="snippet,status",
                body=body,
                media_body=media,
            )

            response = None
            uploaded = 0
            while response is None:
                status, response = request.next_chunk()
                if status:
                    uploaded = int(status.resumable_progress)
                    if progress_callback:
                        progress_callback(uploaded, total_size)

            video_id = response.get("id", "")
            url = f"https://www.youtube.com/shorts/{video_id}"
            self._log(f"✅ Yükleme tamamlandı: {url}")
            quota_tracker.record_upload()
            return {"video_id": video_id, "url": url, "title": title}

        except Exception as e:
            err = str(e)
            if "quotaExceeded" in err:
                self._log("❌ HATA: Günlük API kotası doldu. Yarın tekrar deneyin.")
            elif "forbidden" in err.lower():
                self._log("❌ HATA: Bu hesapta video yükleme yetkisi yok.")
            else:
                self._log(f"❌ Yükleme hatası: {err[:200]}")
            logger.exception("YouTube upload hatası")
            return {"error": err}

    def upload_many(
        self,
        videos: list[dict],
        on_start: Callable | None = None,
        on_done: Callable | None = None,
    ) -> tuple[int, int]:
        """
        Birden fazla video yükler.

        Her video dict'i:
        {file_path, title, description, tags, category_id, privacy}

        Returns: (başarılı, başarısız)
        """
        total = len(videos)
        success = fail = 0

        for idx, video in enumerate(videos, 1):
            if on_start:
                on_start(idx, total, video)

            result = self.upload_video(
                file_path=video.get("file_path", ""),
                title=video.get("title", ""),
                description=video.get("description", ""),
                tags=video.get("tags", []),
                category_id=video.get("category_id", "22"),
                privacy=video.get("privacy", "public"),
                publish_at=video.get("publish_at"), # planlama zamanı pasla
                progress_callback=video.get("progress_callback"),
            )

            ok = "error" not in result
            if ok:
                success += 1
            else:
                fail += 1

            if on_done:
                on_done(idx, total, video, result)

        return success, fail
