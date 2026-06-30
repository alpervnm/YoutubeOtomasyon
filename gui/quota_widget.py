"""
Kota Göstergesi Widget'ı — Header için optimize edilmiş, son derece şık ve kompakt tasarım.
"""
import customtkinter as ctk
from config import (COLOR_BG2, COLOR_BG3, COLOR_TEXT, COLOR_TEXT_MUTED,
                    COLOR_SUCCESS, COLOR_WARNING, COLOR_ERROR)
from utils import quota_tracker


class QuotaWidget(ctk.CTkFrame):
    """
    Günlük YouTube API kota kullanımını gösteren kompakt header widget'ı.
    """

    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self._build()
        self.refresh()

    def _build(self):
        self.columnconfigure(0, weight=1)

        # Bilgi Satırı (Sol: Kalan limit, Sağ: Yüzde)
        info_f = ctk.CTkFrame(self, fg_color="transparent")
        info_f.grid(row=0, column=0, sticky="ew", padx=2, pady=(2, 0))
        info_f.columnconfigure(0, weight=1)

        self._desc_label = ctk.CTkLabel(
            info_f, text="📊 API Kotası yükleniyor...",
            font=ctk.CTkFont("Segoe UI", 10, "bold"),
            text_color=COLOR_TEXT,
        )
        self._desc_label.grid(row=0, column=0, sticky="w")

        self._pct_label = ctk.CTkLabel(
            info_f, text="%0",
            font=ctk.CTkFont("Segoe UI", 10, "bold"),
            text_color=COLOR_TEXT_MUTED,
        )
        self._pct_label.grid(row=0, column=1, sticky="e", padx=(10, 0))

        # Kompakt Progress Bar
        self._bar = ctk.CTkProgressBar(
            self, mode="determinate",
            progress_color=COLOR_SUCCESS,
            fg_color=COLOR_BG2,
            corner_radius=4, height=6,
            width=220
        )
        self._bar.grid(row=1, column=0, sticky="ew", padx=2, pady=(2, 2))
        self._bar.set(0)

    def refresh(self):
        """Kota verilerini okur ve widget'ı günceller."""
        try:
            s = quota_tracker.get_status()
            pct = s["percent"] / 100.0
            used = s["used"]
            limit = s["limit"]
            uploads_left = s["uploads_left"]

            # Duruma göre renk seçimi
            if pct < 0.5:
                color = COLOR_SUCCESS
                status_icon = "🟢"
            elif pct < 0.8:
                color = COLOR_WARNING
                status_icon = "🟡"
            else:
                color = COLOR_ERROR
                status_icon = "🔴"

            self._bar.configure(progress_color=color)
            self._bar.set(pct)

            self._desc_label.configure(
                text=f"{status_icon} Kalan: {uploads_left} video"
            )
            self._pct_label.configure(
                text=f"{s['percent']:.1f}% ({used}/{limit})",
                text_color=color
            )
        except Exception:
            pass

        # 30 saniyede bir otomatik güncelle
        self.after(30_000, self.refresh)
