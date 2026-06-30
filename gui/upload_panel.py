"""
YouTube'a Yükle Paneli — indirilen_videolar/ klasöründen seçim + yükleme
"""
import os
import threading
import tkinter as tk
from datetime import datetime, timedelta
import customtkinter as ctk
from config import (COLOR_BG, COLOR_BG2, COLOR_BG3, COLOR_PRIMARY, COLOR_SECONDARY,
                    COLOR_ACCENT, COLOR_TEXT, COLOR_TEXT_MUTED, COLOR_SUCCESS,
                    COLOR_ERROR, COLOR_WARNING, DOWNLOAD_DIR)
from uploader.youtube_uploader import YouTubeUploader, CATEGORIES, PRIVACY
from gui.quota_widget import QuotaWidget


class UploadPanel(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=2)
        self.rowconfigure(0, weight=1)
        self._uploader = YouTubeUploader(log_callback=self._log)
        self._mp4_files: list[str] = []
        self._check_vars: list[tk.BooleanVar] = []
        self._connected = False
        self._build()

    # ──────────────────────────────────────────
    # UI
    # ──────────────────────────────────────────
    def _build(self):
        self._build_left()
        self._build_right()

    def _build_left(self):
        panel = ctk.CTkFrame(self, fg_color=COLOR_BG2, corner_radius=16)
        panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        panel.columnconfigure(0, weight=1)

        # Başlık
        ctk.CTkLabel(panel, text="📤  YouTube'a Yükle",
                     font=ctk.CTkFont("Segoe UI", 16, "bold"),
                     text_color=COLOR_TEXT).grid(row=0, column=0, sticky="w", padx=20, pady=(20, 2))
        ctk.CTkFrame(panel, fg_color=COLOR_PRIMARY, height=2).grid(
            row=1, column=0, sticky="ew", padx=20, pady=(0, 14))

        # Hesap bağlantısı
        ctk.CTkLabel(panel, text="Google Hesabı",
                     font=ctk.CTkFont("Segoe UI", 11), text_color=COLOR_TEXT_MUTED,
                     ).grid(row=2, column=0, sticky="w", padx=20)

        self._channel_label = ctk.CTkLabel(
            panel, text="Bağlı değil",
            font=ctk.CTkFont("Segoe UI", 12, "bold"), text_color=COLOR_ERROR,
        )
        self._channel_label.grid(row=3, column=0, sticky="w", padx=20, pady=(2, 8))

        auth_f = ctk.CTkFrame(panel, fg_color="transparent")
        auth_f.grid(row=4, column=0, sticky="ew", padx=20, pady=(0, 14))
        auth_f.columnconfigure((0, 1), weight=1)

        self._connect_btn = ctk.CTkButton(
            auth_f, text="🔗  Bağlan", height=36, corner_radius=9,
            fg_color=COLOR_PRIMARY, hover_color=COLOR_SECONDARY, text_color=COLOR_TEXT,
            font=ctk.CTkFont("Segoe UI", 12, "bold"),
            command=self._connect,
        )
        self._connect_btn.grid(row=0, column=0, sticky="ew", padx=(0, 4))

        self._disconnect_btn = ctk.CTkButton(
            auth_f, text="🔌  Bağlantıyı Kes", height=36, corner_radius=9,
            fg_color=COLOR_BG3, hover_color="#7F1D1D", text_color=COLOR_TEXT_MUTED,
            font=ctk.CTkFont("Segoe UI", 11),
            command=self._disconnect, state="disabled",
        )
        self._disconnect_btn.grid(row=0, column=1, sticky="ew", padx=(4, 0))

        # Ayırıcı
        ctk.CTkFrame(panel, fg_color=COLOR_BG3, height=1).grid(
            row=5, column=0, sticky="ew", padx=20, pady=(0, 12))

        # Video Detayları
        ctk.CTkLabel(panel, text="✏️  Video Detayları",
                     font=ctk.CTkFont("Segoe UI", 14, "bold"), text_color=COLOR_TEXT,
                     ).grid(row=6, column=0, sticky="w", padx=20, pady=(0, 8))

        # Başlık
        ctk.CTkLabel(panel, text="Başlık (max 100 karakter)",
                     font=ctk.CTkFont("Segoe UI", 11), text_color=COLOR_TEXT_MUTED,
                     ).grid(row=7, column=0, sticky="w", padx=20)
        self._title_entry = ctk.CTkEntry(
            panel, placeholder_text="Video başlığı...",
            font=ctk.CTkFont("Segoe UI", 12), height=36, corner_radius=8,
            fg_color=COLOR_BG3, text_color=COLOR_TEXT,
            border_color=COLOR_PRIMARY, border_width=2,
        )
        self._title_entry.grid(row=8, column=0, sticky="ew", padx=20, pady=(3, 10))

        # Açıklama
        ctk.CTkLabel(panel, text="Açıklama",
                     font=ctk.CTkFont("Segoe UI", 11), text_color=COLOR_TEXT_MUTED,
                     ).grid(row=9, column=0, sticky="w", padx=20)
        self._desc_box = ctk.CTkTextbox(
            panel, height=80, corner_radius=8,
            fg_color=COLOR_BG3, text_color=COLOR_TEXT,
            border_color=COLOR_BG3, border_width=1,
            font=ctk.CTkFont("Segoe UI", 11),
        )
        self._desc_box.grid(row=10, column=0, sticky="ew", padx=20, pady=(3, 10))

        # Etiketler
        ctk.CTkLabel(panel, text="Etiketler (virgülle ayır)",
                     font=ctk.CTkFont("Segoe UI", 11), text_color=COLOR_TEXT_MUTED,
                     ).grid(row=11, column=0, sticky="w", padx=20)
        self._tags_entry = ctk.CTkEntry(
            panel, placeholder_text="shorts, eğlence, viral",
            font=ctk.CTkFont("Segoe UI", 11), height=34, corner_radius=8,
            fg_color=COLOR_BG3, text_color=COLOR_TEXT,
            border_color=COLOR_BG3, border_width=1,
        )
        self._tags_entry.grid(row=12, column=0, sticky="ew", padx=20, pady=(3, 10))

        # Kategori + Gizlilik
        opt_f = ctk.CTkFrame(panel, fg_color="transparent")
        opt_f.grid(row=13, column=0, sticky="ew", padx=20, pady=(0, 10))
        opt_f.columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(opt_f, text="Kategori", font=ctk.CTkFont("Segoe UI", 11),
                     text_color=COLOR_TEXT_MUTED).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(opt_f, text="Gizlilik", font=ctk.CTkFont("Segoe UI", 11),
                     text_color=COLOR_TEXT_MUTED).grid(row=0, column=1, sticky="w", padx=(8, 0))

        self._cat_var = tk.StringVar(value="Eğlence")
        ctk.CTkOptionMenu(
            opt_f, values=list(CATEGORIES.keys()), variable=self._cat_var,
            fg_color=COLOR_BG3, button_color=COLOR_PRIMARY,
            button_hover_color=COLOR_SECONDARY, text_color=COLOR_TEXT,
            font=ctk.CTkFont("Segoe UI", 11),
        ).grid(row=1, column=0, sticky="ew", pady=(3, 0))

        self._privacy_var = tk.StringVar(value="public")
        privacy_labels = {"public": "🌍 Herkese Açık", "unlisted": "🔗 Listelenmemiş", "private": "🔒 Özel"}
        ctk.CTkOptionMenu(
            opt_f, values=list(privacy_labels.values()),
            variable=tk.StringVar(value="🌍 Herkese Açık"),
            fg_color=COLOR_BG3, button_color=COLOR_PRIMARY,
            button_hover_color=COLOR_SECONDARY, text_color=COLOR_TEXT,
            font=ctk.CTkFont("Segoe UI", 11),
            command=lambda v: self._privacy_var.set(
                {"🌍 Herkese Açık": "public", "🔗 Listelenmemiş": "unlisted", "🔒 Özel": "private"}[v]
            ),
        ).grid(row=1, column=1, sticky="ew", padx=(8, 0), pady=(3, 0))

        # Yükle butonu
        self._upload_btn = ctk.CTkButton(
            panel, text="📤  Seçilenleri Yükle",
            font=ctk.CTkFont("Segoe UI", 13, "bold"), height=44, corner_radius=12,
            fg_color=COLOR_SUCCESS, hover_color="#059669", text_color=COLOR_TEXT,
            state="disabled", command=self._start_upload,
        )
        self._upload_btn.grid(row=14, column=0, sticky="ew", padx=20, pady=(6, 6))

        # Seçim butonları
        sel_f = ctk.CTkFrame(panel, fg_color="transparent")
        sel_f.grid(row=15, column=0, sticky="ew", padx=20, pady=(0, 20))
        sel_f.columnconfigure((0, 1), weight=1)
        ctk.CTkButton(sel_f, text="☑ Tümünü Seç", height=30, corner_radius=8,
                      fg_color=COLOR_BG3, hover_color=COLOR_PRIMARY, text_color=COLOR_TEXT,
                      font=ctk.CTkFont("Segoe UI", 10),
                      command=lambda: [v.set(True) for v in self._check_vars],
                      ).grid(row=0, column=0, sticky="ew", padx=(0, 4))
        ctk.CTkButton(sel_f, text="☐ Seçimi Kaldır", height=30, corner_radius=8,
                      fg_color=COLOR_BG3, hover_color=COLOR_BG, text_color=COLOR_TEXT_MUTED,
                      font=ctk.CTkFont("Segoe UI", 10),
                      command=lambda: [v.set(False) for v in self._check_vars],
                      ).grid(row=0, column=1, sticky="ew", padx=(4, 0))


    def _build_right(self):
        panel = ctk.CTkFrame(self, fg_color=COLOR_BG2, corner_radius=16)
        panel.grid(row=0, column=1, sticky="nsew")
        panel.columnconfigure(0, weight=1)
        panel.rowconfigure(1, weight=1)

        # Başlık
        hdr = ctk.CTkFrame(panel, fg_color="transparent")
        hdr.grid(row=0, column=0, sticky="ew", padx=20, pady=(18, 4))
        hdr.columnconfigure(0, weight=1)

        ctk.CTkLabel(hdr, text="📂  İndirilen Videolar",
                     font=ctk.CTkFont("Segoe UI", 15, "bold"), text_color=COLOR_TEXT,
                     ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(hdr, text="🔄 Yenile", width=80, height=28, corner_radius=8,
                      fg_color=COLOR_BG3, hover_color=COLOR_PRIMARY, text_color=COLOR_TEXT,
                      font=ctk.CTkFont("Segoe UI", 10),
                      command=self._refresh_files,
                      ).grid(row=0, column=1, sticky="e")

        ctk.CTkFrame(panel, fg_color=COLOR_PRIMARY, height=2).grid(
            row=0, column=0, sticky="ew", padx=20, pady=(50, 0))

        # Dosya listesi
        self._file_list = ctk.CTkScrollableFrame(
            panel, fg_color=COLOR_BG3, corner_radius=12,
            scrollbar_button_color=COLOR_PRIMARY,
        )
        self._file_list.grid(row=1, column=0, sticky="nsew", padx=16, pady=10)
        self._file_list.columnconfigure(0, weight=1)

        self._empty_lbl = ctk.CTkLabel(
            self._file_list,
            text="indirilen_videolar/ klasöründe\nhenüz MP4 dosyası yok.\n\nÖnce 'Ara & İndir' sekmesinden\nvideo indirin.",
            font=ctk.CTkFont("Segoe UI", 12), text_color=COLOR_TEXT_MUTED, justify="center",
        )
        self._empty_lbl.grid(row=0, column=0, pady=50)

        # Progress + Log
        prog_f = ctk.CTkFrame(panel, fg_color="transparent")
        prog_f.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 6))
        prog_f.columnconfigure(0, weight=1)

        self._prog_label = ctk.CTkLabel(prog_f, text="",
                                         font=ctk.CTkFont("Segoe UI", 11),
                                         text_color=COLOR_TEXT_MUTED)
        self._prog_label.grid(row=0, column=0, sticky="w", pady=(0, 3))

        self._prog_bar = ctk.CTkProgressBar(
            prog_f, mode="determinate",
            progress_color=COLOR_SUCCESS, fg_color=COLOR_BG3,
            corner_radius=8, height=9,
        )
        self._prog_bar.grid(row=1, column=0, sticky="ew")
        self._prog_bar.set(0)
        self._prog_bar.grid_remove()

        # Log kutusu
        self._log_box = ctk.CTkTextbox(
            panel, height=100, corner_radius=10,
            fg_color=COLOR_BG3, text_color=COLOR_TEXT_MUTED,
            font=ctk.CTkFont("Consolas", 10), state="disabled",
        )
        self._log_box.grid(row=3, column=0, sticky="ew", padx=16, pady=(0, 12))

        # İlk yükleme
        self._refresh_files()

    # ──────────────────────────────────────────
    # Dosya Listesi
    # ──────────────────────────────────────────
    def _refresh_files(self):
        """indirilen_videolar/ klasöründeki MP4'leri listeler."""
        for w in self._file_list.winfo_children():
            if w != self._empty_lbl:
                w.destroy()
        self._check_vars = []
        self._time_entries = [] # zamanlayıcı giriş kutuları listesi
        self._mp4_files = []

        if not os.path.isdir(DOWNLOAD_DIR):
            self._empty_lbl.grid()
            return

        files = [f for f in os.listdir(DOWNLOAD_DIR)
                 if f.lower().endswith(".mp4")]

        if not files:
            self._empty_lbl.grid()
            return

        self._empty_lbl.grid_remove()

        for i, fname in enumerate(sorted(files)):
            full_path = os.path.join(DOWNLOAD_DIR, fname)
            self._mp4_files.append(full_path)
            self._add_file_row(i, fname, full_path)

        self._update_upload_btn()

    def _add_file_row(self, index: int, fname: str, full_path: str):
        size_mb = os.path.getsize(full_path) / 1024 / 1024
        var = tk.BooleanVar(value=True)
        self._check_vars.append(var)
        var.trace_add("write", lambda *_: self._update_upload_btn())

        row = ctk.CTkFrame(
            self._file_list, fg_color=COLOR_BG2,
            corner_radius=10, border_width=1, border_color=COLOR_BG3,
        )
        row.grid(row=index, column=0, sticky="ew", pady=3, padx=2)
        row.columnconfigure(1, weight=1)

        ctk.CTkCheckBox(
            row, text="", variable=var, width=24,
            fg_color=COLOR_SUCCESS, hover_color="#059669",
            border_color=COLOR_TEXT_MUTED, checkmark_color="white",
        ).grid(row=0, column=0, padx=(10, 6), pady=12)

        info = ctk.CTkFrame(row, fg_color="transparent")
        info.grid(row=0, column=1, sticky="ew", pady=10)
        info.columnconfigure(0, weight=1)

        display = fname[:50] + ("..." if len(fname) > 50 else "")
        ctk.CTkLabel(info, text=display,
                     font=ctk.CTkFont("Segoe UI", 11, "bold"),
                     text_color=COLOR_TEXT, anchor="w",
                     ).grid(row=0, column=0, sticky="ew")
        ctk.CTkLabel(info, text=f"{size_mb:.1f} MB",
                     font=ctk.CTkFont("Segoe UI", 10),
                     text_color=COLOR_TEXT_MUTED, anchor="w",
                     ).grid(row=1, column=0, sticky="ew")

        # Zamanlama Kutusu (Sağ tarafa yerleşir)
        time_f = ctk.CTkFrame(row, fg_color="transparent")
        time_f.grid(row=0, column=2, padx=(10, 15), pady=10)
        
        ctk.CTkLabel(time_f, text="📅 Planla (GG.AA.YYYY SS:DD)",
                     font=ctk.CTkFont("Segoe UI", 9, "bold"),
                     text_color=COLOR_TEXT_MUTED,
                     ).grid(row=0, column=0, sticky="w", pady=(0, 2))
        
        time_entry = ctk.CTkEntry(
            time_f, width=150, height=28, corner_radius=6,
            placeholder_text="Örn: 01.07.2026 18:30",
            font=ctk.CTkFont("Consolas", 10),
            fg_color=COLOR_BG3, border_color=COLOR_BG
        )
        time_entry.grid(row=1, column=0)
        self._time_entries.append(time_entry)

    def _update_upload_btn(self):
        selected = sum(1 for v in self._check_vars if v.get())
        if self._connected and selected > 0:
            self._upload_btn.configure(state="normal",
                                        text=f"📤  {selected} Video Yükle")
        else:
            self._upload_btn.configure(state="disabled",
                                        text="📤  Seçilenleri Yükle")

    # ──────────────────────────────────────────
    # Hesap Bağlantısı
    # ──────────────────────────────────────────
    def _connect(self):
        self._connect_btn.configure(state="disabled", text="⏳  Bağlanıyor...")
        self._show_auth_dialog()

    def _show_auth_dialog(self):
        """OAuth sırasında kullanıcıya açık uyarı gösterir."""
        self._auth_dlg = ctk.CTkToplevel(self)
        self._auth_dlg.title("Google Hesabı Bağlantısı")
        self._auth_dlg.geometry("460x280")
        self._auth_dlg.resizable(False, False)
        self._auth_dlg.configure(fg_color=COLOR_BG2)
        self._auth_dlg.grab_set()  # modal — arka pencereyi bloke etmez ama öne çıkar
        self._auth_dlg.protocol("WM_DELETE_WINDOW", lambda: None)  # X'i devre dışı bırak

        ctk.CTkLabel(
            self._auth_dlg,
            text="🌐  Tarayıcıda Google Girişi",
            font=ctk.CTkFont("Segoe UI", 18, "bold"),
            text_color=COLOR_ACCENT,
        ).pack(pady=(28, 8))

        ctk.CTkLabel(
            self._auth_dlg,
            text="Tarayıcı penceresi açıldı.\n\n"
                 "✅  Google hesabını seç\n"
                 "✅  İzin ver butonuna bas\n"
                 "✅  Tarayıcı kapanınca buraya dön\n\n"
                 "⛔  Bu pencereyi ve uygulamayı KAPATMA!",
            font=ctk.CTkFont("Segoe UI", 13),
            text_color=COLOR_TEXT,
            justify="center",
        ).pack(padx=24)

        self._auth_status = ctk.CTkLabel(
            self._auth_dlg,
            text="⏳  Tarayıcıda onay bekleniyor...",
            font=ctk.CTkFont("Segoe UI", 11),
            text_color=COLOR_TEXT_MUTED,
        )
        self._auth_status.pack(pady=(16, 0))

        # Auth worker'ı başlat
        self._log("🌐 Google hesabına bağlanılıyor (tarayıcı açılacak)...")
        threading.Thread(target=self._connect_worker, daemon=True).start()

    def _connect_worker(self):
        ok = self._uploader.authenticate()
        if ok:
            info = self._uploader.get_channel_info()
            self.after(0, self._on_connected, info)
        else:
            self.after(0, self._on_connect_failed)


    def _on_connected(self, info: dict):
        self._connected = True
        name = info.get("title", "Bilinmeyen Kanal")
        self._channel_label.configure(text=f"✅  {name}", text_color=COLOR_SUCCESS)
        self._connect_btn.configure(state="disabled", text="✅  Bağlı")
        self._disconnect_btn.configure(state="normal")
        self._update_upload_btn()
        self._log(f"✅ Bağlandı: {name}")
        # Diyaloğu kapat
        try:
            self._auth_dlg.destroy()
        except Exception:
            pass


    def _on_connect_failed(self):
        self._connect_btn.configure(state="normal", text="🔗  Bağlan")
        self._log("❌ Bağlantı kurulamadı.")
        try:
            self._auth_dlg.destroy()
        except Exception:
            pass


    def _disconnect(self):
        self._uploader.disconnect()
        self._connected = False
        self._channel_label.configure(text="Bağlı değil", text_color=COLOR_ERROR)
        self._connect_btn.configure(state="normal", text="🔗  Bağlan")
        self._disconnect_btn.configure(state="disabled")
        self._update_upload_btn()

    # ──────────────────────────────────────────
    # Yükleme
    # ──────────────────────────────────────────
    def _start_upload(self):
        # Seçili videolar, check_vars ve time_entries listesini zip'liyoruz
        selected = []
        for fp, chk, entry in zip(self._mp4_files, self._check_vars, self._time_entries):
            if chk.get():
                selected.append((fp, entry))
                
        if not selected:
            return

        title = self._title_entry.get().strip()
        description = self._desc_box.get("1.0", "end").strip()
        tags_raw = self._tags_entry.get().strip()
        tags = [t.strip() for t in tags_raw.split(",") if t.strip()] if tags_raw else []
        category_id = CATEGORIES.get(self._cat_var.get(), "24")
        privacy = self._privacy_var.get()

        videos = []
        for fp, entry in selected:
            fname = os.path.splitext(os.path.basename(fp))[0]
            raw_time = entry.get().strip()
            
            publish_at_utc = None
            if raw_time:
                try:
                    # Giriş formatını parse et: GG.AA.YYYY SS:DD
                    local_dt = datetime.strptime(raw_time, "%d.%m.%Y %H:%M")
                    
                    # YouTube planlama için videonun gelecekteki bir zaman olması gerekir
                    now = datetime.now()
                    if local_dt <= now:
                        self._log(f"⚠️ Hata: {fname[:30]}... için planlama zamanı geçmişte olamaz!")
                        return
                    
                    # Türkiye UTC+3 olduğu için UTC'ye çevirmek için 3 saat çıkartıyoruz
                    utc_dt = local_dt - timedelta(hours=3)
                    
                    # YouTube API ISO 8601 formatı ister: YYYY-MM-DDTHH:MM:SSZ
                    publish_at_utc = utc_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
                except ValueError:
                    self._log(f"❌ Format Hatası: '{raw_time}' geçersiz tarih formatı!")
                    self._log("   Lütfen GG.AA.YYYY SS:DD formatında yazın (Örn: 01.07.2026 18:30)")
                    return

            videos.append({
                "file_path": fp,
                "title": title if title else fname[:100],
                "description": description,
                "tags": tags,
                "category_id": category_id,
                "privacy": privacy,
                "publish_at": publish_at_utc,
            })

        self._upload_btn.configure(state="disabled", text="⏳  Yükleniyor...")
        self._prog_bar.grid()
        self._prog_bar.set(0)

        threading.Thread(target=self._upload_worker, args=(videos,), daemon=True).start()

    def _upload_worker(self, videos: list[dict]):
        total = len(videos)

        def on_start(idx, tot, video):
            fname = os.path.basename(video["file_path"])
            self.after(0, self._prog_label.configure,
                       {"text": f"Yükleniyor {idx}/{tot}: {fname[:55]}"})
            self.after(0, self._prog_bar.set, (idx - 1) / tot)

        def on_done(idx, tot, video, result):
            self.after(0, self._prog_bar.set, idx / tot)
            if "error" not in result:
                self.after(0, self._log, f"✅ #{idx} yüklendi: {result.get('url', '')}")
            else:
                self.after(0, self._log, f"❌ #{idx} başarısız: {result.get('error','')[:80]}")

        success, fail = self._uploader.upload_many(videos, on_start, on_done)
        self.after(0, self._on_upload_done, success, fail)

    def _on_upload_done(self, success: int, fail: int):
        self._prog_bar.set(1.0)
        self._prog_label.configure(
            text=f"✅ {success} yükleme başarılı  •  ❌ {fail} başarısız"
        )
        self._update_upload_btn()
        self._log(f"🎉 Tamamlandı: {success} başarılı, {fail} başarısız.")

    # ──────────────────────────────────────────
    # Log
    # ──────────────────────────────────────────
    def _log(self, msg: str):
        self._log_box.configure(state="normal")
        self._log_box.insert("end", msg + "\n")
        self._log_box.see("end")
        self._log_box.configure(state="disabled")
