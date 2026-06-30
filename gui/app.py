"""
Ana CustomTkinter Uygulama Penceresi — YouTube Shorts odaklı
"""
import threading
import tkinter as tk
import webbrowser
import customtkinter as ctk
from config import *
from scraper.youtube_scraper import YouTubeScraper
from downloader.video_downloader import VideoDownloader
from gui.settings_panel import SettingsWindow
from gui.upload_panel import UploadPanel
from gui.quota_widget import QuotaWidget


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("🎬 YouTube Shorts Downloader")
        self.geometry("1100x820")
        self.minsize(900, 680)
        self.configure(fg_color=COLOR_BG)
        self._found_videos: list[dict] = []
        self._check_vars: list[tk.BooleanVar] = []
        self._build_ui()

    # ────────────────────────────────────────────────────
    # UI İnşası
    # ────────────────────────────────────────────────────
    def _build_ui(self):
        # Header
        header = ctk.CTkFrame(self, fg_color=COLOR_BG2, corner_radius=0, height=68)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        ctk.CTkLabel(
            header, text="🎬  YouTube Shorts Manager",
            font=ctk.CTkFont("Segoe UI", 22, "bold"), text_color=COLOR_ACCENT,
        ).pack(side="left", padx=24, pady=14)

        ctk.CTkLabel(
            header, text="Ara · İzle · İndir · Yükle",
            font=ctk.CTkFont("Segoe UI", 12), text_color=COLOR_TEXT_MUTED,
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            header, text="⚙️  Ayarlar", width=110, height=34, corner_radius=10,
            fg_color=COLOR_BG3, hover_color=COLOR_PRIMARY, text_color=COLOR_TEXT,
            font=ctk.CTkFont("Segoe UI", 12, "bold"),
            command=lambda: SettingsWindow(self),
        ).pack(side="right", padx=20, pady=16)

        # ── Kota Göstergesi (Header Kompakt) ──
        quota_card = QuotaWidget(header)
        quota_card.pack(side="right", padx=(0, 10), pady=8, fill="y")
        # Widget'ı daha kompakt hale getirmek için yükseklik ve iç dolgu tasarımı header'a uygun


        # Status bar (alta sabitlenir)
        self._status_var = tk.StringVar(value="Hazır.")
        sb = ctk.CTkFrame(self, fg_color=COLOR_BG2, corner_radius=0, height=28)
        sb.pack(fill="x", side="bottom")
        sb.pack_propagate(False)
        ctk.CTkLabel(sb, textvariable=self._status_var,
                     font=ctk.CTkFont("Segoe UI", 11), text_color=COLOR_TEXT_MUTED,
                     ).pack(side="left", padx=14, pady=4)

        # ── Sekme Sistemi ──────────────────────────────
        tabs = ctk.CTkTabview(
            self, fg_color=COLOR_BG2,
            segmented_button_fg_color=COLOR_BG3,
            segmented_button_selected_color=COLOR_PRIMARY,
            segmented_button_selected_hover_color=COLOR_SECONDARY,
            segmented_button_unselected_color=COLOR_BG3,
            segmented_button_unselected_hover_color=COLOR_BG,
            text_color=COLOR_TEXT,
            corner_radius=16,
        )
        tabs.pack(fill="both", expand=True, padx=16, pady=10)

        # Sekme 1: Ara & İndir
        tab1 = tabs.add("  🔍  Ara & İndir  ")
        tab1.columnconfigure(0, weight=1)
        tab1.columnconfigure(1, weight=2)
        tab1.rowconfigure(0, weight=1)
        self._build_left(tab1)
        self._build_right(tab1)

        # Sekme 2: YouTube'a Yükle
        tab2 = tabs.add("  📤  YouTube'a Yükle  ")
        tab2.columnconfigure(0, weight=1)
        tab2.rowconfigure(0, weight=1)
        upload = UploadPanel(tab2)
        upload.grid(row=0, column=0, sticky="nsew")

    # ── Sol Panel ──────────────────────────────────────
    def _build_left(self, parent):
        panel = ctk.CTkFrame(parent, fg_color=COLOR_BG2, corner_radius=16)
        panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        panel.columnconfigure(0, weight=1)

        ctk.CTkLabel(panel, text="🔍  Arama",
                     font=ctk.CTkFont("Segoe UI", 16, "bold"), text_color=COLOR_TEXT,
                     ).grid(row=0, column=0, sticky="w", padx=20, pady=(20, 2))
        ctk.CTkFrame(panel, fg_color=COLOR_PRIMARY, height=2).grid(
            row=1, column=0, sticky="ew", padx=20, pady=(0, 14))

        # Arama kutusu
        ctk.CTkLabel(panel, text="Arama Terimi", font=ctk.CTkFont("Segoe UI", 11),
                     text_color=COLOR_TEXT_MUTED).grid(row=2, column=0, sticky="w", padx=20)
        self._search_entry = ctk.CTkEntry(
            panel, placeholder_text="Örn: Dünya Kupası, funny cats...",
            font=ctk.CTkFont("Segoe UI", 13), height=42, corner_radius=10,
            border_color=COLOR_PRIMARY, border_width=2,
            fg_color=COLOR_BG3, text_color=COLOR_TEXT,
        )
        self._search_entry.grid(row=3, column=0, sticky="ew", padx=20, pady=(4, 14))
        self._search_entry.bind("<Return>", lambda e: self._start_search())

        # Video sayısı
        ctk.CTkLabel(panel, text="Kaç video bulunacak?",
                     font=ctk.CTkFont("Segoe UI", 11), text_color=COLOR_TEXT_MUTED,
                     ).grid(row=4, column=0, sticky="w", padx=20)

        cnt_f = ctk.CTkFrame(panel, fg_color="transparent")
        cnt_f.grid(row=5, column=0, sticky="ew", padx=20, pady=(4, 18))
        cnt_f.columnconfigure(0, weight=1)

        self._count_var = tk.IntVar(value=10)
        ctk.CTkSlider(
            cnt_f, from_=1, to=MAX_VIDEO_COUNT, variable=self._count_var,
            button_color=COLOR_PRIMARY, button_hover_color=COLOR_ACCENT,
            progress_color=COLOR_PRIMARY, fg_color=COLOR_BG3,
            command=lambda v: self._count_var.set(int(v)),
        ).grid(row=0, column=0, sticky="ew", pady=(0, 4))

        lbl_f = ctk.CTkFrame(cnt_f, fg_color="transparent")
        lbl_f.grid(row=1, column=0, sticky="ew")
        lbl_f.columnconfigure(1, weight=1)
        ctk.CTkLabel(lbl_f, text="1", font=ctk.CTkFont("Segoe UI", 10),
                     text_color=COLOR_TEXT_MUTED).grid(row=0, column=0)
        ctk.CTkLabel(lbl_f, textvariable=self._count_var,
                     font=ctk.CTkFont("Segoe UI", 17, "bold"),
                     text_color=COLOR_ACCENT).grid(row=0, column=1)
        ctk.CTkLabel(lbl_f, text=str(MAX_VIDEO_COUNT),
                     font=ctk.CTkFont("Segoe UI", 10),
                     text_color=COLOR_TEXT_MUTED).grid(row=0, column=2)

        # Ara butonu
        self._search_btn = ctk.CTkButton(
            panel, text="🔍  Ara",
            font=ctk.CTkFont("Segoe UI", 14, "bold"), height=46, corner_radius=12,
            fg_color=COLOR_PRIMARY, hover_color=COLOR_SECONDARY, text_color=COLOR_TEXT,
            command=self._start_search,
        )
        self._search_btn.grid(row=6, column=0, sticky="ew", padx=20, pady=(0, 10))

        ctk.CTkButton(
            panel, text="📁  İndirilen Klasörü Aç",
            font=ctk.CTkFont("Segoe UI", 11), height=34, corner_radius=10,
            fg_color=COLOR_BG3, hover_color=COLOR_BG, text_color=COLOR_TEXT_MUTED,
            command=self._open_folder,
        ).grid(row=7, column=0, sticky="ew", padx=20, pady=(0, 14))

        # ── Seçim İstatistikleri ──
        ctk.CTkFrame(panel, fg_color=COLOR_BG3, height=1).grid(
            row=8, column=0, sticky="ew", padx=20, pady=(0, 12))

        ctk.CTkLabel(panel, text="📋  Seçim İşlemleri",
                     font=ctk.CTkFont("Segoe UI", 14, "bold"), text_color=COLOR_TEXT,
                     ).grid(row=9, column=0, sticky="w", padx=20, pady=(0, 8))

        self._sel_info = ctk.CTkLabel(
            panel, text="Seçili: 0 / 0",
            font=ctk.CTkFont("Segoe UI", 12), text_color=COLOR_ACCENT,
        )
        self._sel_info.grid(row=10, column=0, sticky="w", padx=20, pady=(0, 8))

        sel_f = ctk.CTkFrame(panel, fg_color="transparent")
        sel_f.grid(row=11, column=0, sticky="ew", padx=20, pady=(0, 6))
        sel_f.columnconfigure((0, 1), weight=1)

        ctk.CTkButton(
            sel_f, text="☑ Tümünü Seç", height=34, corner_radius=8,
            fg_color=COLOR_BG3, hover_color=COLOR_PRIMARY, text_color=COLOR_TEXT,
            font=ctk.CTkFont("Segoe UI", 11),
            command=self._select_all,
        ).grid(row=0, column=0, sticky="ew", padx=(0, 4))

        ctk.CTkButton(
            sel_f, text="☐ Seçimi Kaldır", height=34, corner_radius=8,
            fg_color=COLOR_BG3, hover_color=COLOR_BG, text_color=COLOR_TEXT_MUTED,
            font=ctk.CTkFont("Segoe UI", 11),
            command=self._deselect_all,
        ).grid(row=0, column=1, sticky="ew", padx=(4, 0))

        ctk.CTkButton(
            panel, text="🗑  Seçilenleri Listeden Sil",
            font=ctk.CTkFont("Segoe UI", 11, "bold"), height=36, corner_radius=10,
            fg_color="#7F1D1D", hover_color="#991B1B", text_color=COLOR_TEXT,
            command=self._delete_selected,
        ).grid(row=12, column=0, sticky="ew", padx=20, pady=(4, 4))

        self._download_sel_btn = ctk.CTkButton(
            panel, text="⬇️  Seçilenleri İndir",
            font=ctk.CTkFont("Segoe UI", 12, "bold"), height=42, corner_radius=12,
            fg_color=COLOR_SUCCESS, hover_color="#059669", text_color=COLOR_TEXT,
            state="disabled", command=self._start_download,
        )
        self._download_sel_btn.grid(row=13, column=0, sticky="ew", padx=20, pady=(4, 20))

    # ── Sağ Panel ──────────────────────────────────────
    def _build_right(self, parent):
        panel = ctk.CTkFrame(parent, fg_color=COLOR_BG2, corner_radius=16)
        panel.grid(row=0, column=1, sticky="nsew")
        panel.columnconfigure(0, weight=1)
        panel.rowconfigure(1, weight=1)

        # Başlık
        hdr = ctk.CTkFrame(panel, fg_color="transparent")
        hdr.grid(row=0, column=0, sticky="ew", padx=20, pady=(18, 4))
        hdr.columnconfigure(0, weight=1)

        ctk.CTkLabel(hdr, text="📋  Bulunan Shorts Videoları",
                     font=ctk.CTkFont("Segoe UI", 15, "bold"), text_color=COLOR_TEXT,
                     ).grid(row=0, column=0, sticky="w")

        self._count_label = ctk.CTkLabel(hdr, text="",
                                          font=ctk.CTkFont("Segoe UI", 11),
                                          text_color=COLOR_ACCENT)
        self._count_label.grid(row=0, column=1, sticky="e")

        ctk.CTkFrame(panel, fg_color=COLOR_PRIMARY, height=2).grid(
            row=0, column=0, sticky="ew", padx=20, pady=(50, 0))

        # Scrollable liste
        self._list_frame = ctk.CTkScrollableFrame(
            panel, fg_color=COLOR_BG3, corner_radius=12,
            scrollbar_button_color=COLOR_PRIMARY,
        )
        self._list_frame.grid(row=1, column=0, sticky="nsew", padx=16, pady=10)
        self._list_frame.columnconfigure(0, weight=1)

        self._empty_label = ctk.CTkLabel(
            self._list_frame,
            text="Henüz arama yapılmadı.\nSol panelden bir terim girin ve 'Ara' butonuna basın.",
            font=ctk.CTkFont("Segoe UI", 13), text_color=COLOR_TEXT_MUTED, justify="center",
        )
        self._empty_label.grid(row=0, column=0, pady=60)

        # Progress
        prog_f = ctk.CTkFrame(panel, fg_color="transparent")
        prog_f.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 6))
        prog_f.columnconfigure(0, weight=1)

        self._prog_label = ctk.CTkLabel(prog_f, text="",
                                         font=ctk.CTkFont("Segoe UI", 11),
                                         text_color=COLOR_TEXT_MUTED)
        self._prog_label.grid(row=0, column=0, sticky="w", pady=(0, 3))

        self._prog_bar = ctk.CTkProgressBar(
            prog_f, mode="indeterminate",
            progress_color=COLOR_PRIMARY, fg_color=COLOR_BG3,
            corner_radius=8, height=9,
        )
        self._prog_bar.grid(row=1, column=0, sticky="ew")
        self._prog_bar.grid_remove()

    # ────────────────────────────────────────────────────
    # Arama
    # ────────────────────────────────────────────────────
    def _start_search(self):
        query = self._search_entry.get().strip()
        if not query:
            self._status("⚠️ Lütfen bir arama terimi girin.")
            return

        self._clear_list()
        self._search_btn.configure(state="disabled", text="⏳  Aranıyor...")
        self._download_sel_btn.configure(state="disabled")
        self._show_progress(True)
        self._status(f"🔍 '{query}' için Shorts aranıyor...")

        threading.Thread(
            target=self._search_worker,
            args=(query, self._count_var.get()),
            daemon=True,
        ).start()

    def _search_worker(self, query: str, count: int):
        try:
            scraper = YouTubeScraper(progress_callback=lambda m: self.after(0, self._status, m))
            results = scraper.search(query, count)
        except Exception as e:
            results = []
            self.after(0, self._status, f"❌ Hata: {e}")
        self.after(0, self._on_search_done, results)

    def _on_search_done(self, results: list[dict]):
        self._show_progress(False)
        self._search_btn.configure(state="normal", text="🔍  Ara")
        self._found_videos = results

        if results:
            self._populate_list(results)
            self._count_label.configure(text=f"{len(results)} video bulundu")
            self._download_sel_btn.configure(state="normal")
            self._status(f"✅ {len(results)} Shorts bulundu. Video seçin ve indirin.")
        else:
            self._empty_label.configure(text="Sonuç bulunamadı.\nFarklı bir terim deneyin.")
            self._empty_label.grid()
            self._status("😔 Shorts bulunamadı. Farklı arama terimi deneyin.")
        self._update_sel_info()

    # ────────────────────────────────────────────────────
    # Liste
    # ────────────────────────────────────────────────────
    def _populate_list(self, videos: list[dict]):
        self._empty_label.grid_remove()
        for w in self._list_frame.winfo_children():
            if w != self._empty_label:
                w.destroy()
        self._check_vars = []
        for i, video in enumerate(videos):
            self._add_row(i, video)

    def _add_row(self, index: int, video: dict):
        title = video.get("title", "Başlık Yok")
        url = video.get("url", "")
        duration = video.get("duration", 0)
        dur_str = f"{int(duration)}s" if duration else "Shorts"

        var = tk.BooleanVar(value=True)
        self._check_vars.append(var)
        var.trace_add("write", lambda *_: self._update_sel_info())

        row = ctk.CTkFrame(
            self._list_frame, fg_color=COLOR_BG2,
            corner_radius=10, border_width=1, border_color=COLOR_BG3,
        )
        row.grid(row=index, column=0, sticky="ew", pady=3, padx=2)
        row.columnconfigure(1, weight=1)

        # Checkbox
        ctk.CTkCheckBox(
            row, text="", variable=var, width=24,
            fg_color=COLOR_PRIMARY, hover_color=COLOR_ACCENT,
            border_color=COLOR_TEXT_MUTED, checkmark_color="white",
        ).grid(row=0, column=0, padx=(10, 4), pady=10)

        # Süre rozeti
        ctk.CTkLabel(
            row, text=dur_str,
            font=ctk.CTkFont("Segoe UI", 9, "bold"),
            fg_color="#FF0000", text_color="white",
            corner_radius=5, width=36, height=18,
        ).grid(row=0, column=0, padx=(36, 0), pady=10, sticky="n")

        # Başlık + URL
        info = ctk.CTkFrame(row, fg_color="transparent")
        info.grid(row=0, column=1, sticky="ew", pady=8, padx=4)
        info.columnconfigure(0, weight=1)

        ctk.CTkLabel(
            info,
            text=title[:85] + ("..." if len(title) > 85 else ""),
            font=ctk.CTkFont("Segoe UI", 12, "bold"),
            text_color=COLOR_TEXT, anchor="w",
        ).grid(row=0, column=0, sticky="ew")

        ctk.CTkLabel(
            info,
            text=url[:75] + ("..." if len(url) > 75 else ""),
            font=ctk.CTkFont("Segoe UI", 9),
            text_color=COLOR_TEXT_MUTED, anchor="w",
        ).grid(row=1, column=0, sticky="ew")

        # Sıra no + İzle butonu
        right_f = ctk.CTkFrame(row, fg_color="transparent")
        right_f.grid(row=0, column=2, padx=8, pady=8)

        ctk.CTkLabel(
            right_f, text=f"#{index + 1}",
            font=ctk.CTkFont("Segoe UI", 10), text_color=COLOR_TEXT_MUTED,
        ).grid(row=0, column=0, pady=(0, 4))

        ctk.CTkButton(
            right_f, text="▶ İzle",
            font=ctk.CTkFont("Segoe UI", 10, "bold"),
            width=62, height=26, corner_radius=6,
            fg_color="#FF0000", hover_color="#CC0000", text_color="white",
            command=lambda u=url: webbrowser.open(u),
        ).grid(row=1, column=0)

    # ────────────────────────────────────────────────────
    # Seçim İşlemleri
    # ────────────────────────────────────────────────────
    def _select_all(self):
        for v in self._check_vars:
            v.set(True)

    def _deselect_all(self):
        for v in self._check_vars:
            v.set(False)

    def _update_sel_info(self):
        total = len(self._check_vars)
        selected = sum(1 for v in self._check_vars if v.get())
        self._sel_info.configure(text=f"Seçili: {selected} / {total}")
        state = "normal" if selected > 0 else "disabled"
        self._download_sel_btn.configure(state=state)

    def _delete_selected(self):
        if not self._found_videos:
            return
        keep_videos = []
        keep_vars = []
        for video, var in zip(self._found_videos, self._check_vars):
            if not var.get():
                keep_videos.append(video)
                keep_vars.append(var)

        self._found_videos = keep_videos
        removed = len(self._check_vars) - len(keep_vars)
        self._check_vars = []

        if self._found_videos:
            self._populate_list(self._found_videos)
        else:
            self._clear_list()

        self._count_label.configure(
            text=f"{len(self._found_videos)} video" if self._found_videos else ""
        )
        self._update_sel_info()
        self._status(f"🗑 {removed} video listeden silindi.")

    # ────────────────────────────────────────────────────
    # İndirme
    # ────────────────────────────────────────────────────
    def _start_download(self):
        selected = [v for v, chk in zip(self._found_videos, self._check_vars) if chk.get()]
        if not selected:
            self._status("⚠️ İndirilecek video seçilmedi.")
            return

        self._download_sel_btn.configure(state="disabled", text="⏳  İndiriliyor...")
        self._search_btn.configure(state="disabled")
        self._show_progress(True, indeterminate=False)
        self._prog_bar.set(0)
        self._status(f"⬇️ {len(selected)} video indiriliyor...")

        threading.Thread(
            target=self._download_worker,
            args=(selected,),
            daemon=True,
        ).start()

    def _download_worker(self, videos: list[dict]):
        total = len(videos)

        def on_start(idx, tot, video):
            pct = (idx - 1) / tot
            self.after(0, self._prog_bar.set, pct)
            self.after(0, self._prog_label.configure,
                       {"text": f"İndiriliyor {idx}/{tot}: {video.get('title','')[:55]}"})
            self.after(0, self._status,
                       f"⬇️ [{idx}/{tot}]: {video.get('title','')[:60]}")

        def on_done(idx, tot, video, ok):
            self.after(0, self._prog_bar.set, idx / tot)
            self._mark_row_done(video, ok)

        def on_progress(d):
            pass  # progress hook

        downloader = VideoDownloader(
            progress_callback=on_progress,
            log_callback=lambda m: self.after(0, self._status, m),
        )
        success, fail = downloader.download_all(videos, on_start, on_done)
        self.after(0, self._on_download_done, success, fail)

    def _mark_row_done(self, video: dict, ok: bool):
        """İndirilen videonun satırını renklendir."""
        try:
            idx = self._found_videos.index(video)
            rows = [w for w in self._list_frame.winfo_children()
                    if w != self._empty_label]
            if idx < len(rows):
                color = COLOR_SUCCESS if ok else COLOR_ERROR
                self.after(0, rows[idx].configure, {"border_color": color, "border_width": 2})
        except (ValueError, Exception):
            pass

    def _on_download_done(self, success: int, fail: int):
        self._prog_bar.set(1.0)
        self._prog_label.configure(
            text=f"✅ {success} başarılı  •  ❌ {fail} başarısız"
        )
        self._status(
            f"🎉 Tamamlandı! {success} video indirildi, {fail} başarısız. → indirilen_videolar/",
        )
        self._download_sel_btn.configure(state="normal", text="⬇️  Seçilenleri İndir")
        self._search_btn.configure(state="normal")

    # ────────────────────────────────────────────────────
    # Yardımcılar
    # ────────────────────────────────────────────────────
    def _clear_list(self):
        self._found_videos = []
        self._check_vars = []
        for w in self._list_frame.winfo_children():
            if w != self._empty_label:
                w.destroy()
        self._empty_label.configure(
            text="Henüz arama yapılmadı.\nSol panelden bir terim girin ve 'Ara' butonuna basın."
        )
        self._empty_label.grid()
        self._count_label.configure(text="")
        self._sel_info.configure(text="Seçili: 0 / 0")

    def _show_progress(self, show: bool, indeterminate: bool = True):
        if show:
            self._prog_bar.grid()
            if indeterminate:
                self._prog_bar.configure(mode="indeterminate")
                self._prog_bar.start()
            else:
                self._prog_bar.stop()
                self._prog_bar.configure(mode="determinate")
        else:
            self._prog_bar.stop()
            self._prog_bar.grid_remove()
            self._prog_label.configure(text="")

    def _status(self, msg: str):
        self._status_var.set(msg)

    def _open_folder(self):
        import subprocess
        import os
        os.makedirs(DOWNLOAD_DIR, exist_ok=True)
        subprocess.Popen(f'explorer "{DOWNLOAD_DIR}"')
