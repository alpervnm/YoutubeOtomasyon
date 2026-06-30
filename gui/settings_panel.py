"""
Ayarlar Penceresi — İndirici seçenekleri.
config.json üzerinden okur/yazar.
"""
import tkinter as tk
import customtkinter as ctk
from utils.settings_manager import load_settings, save_settings
from config import COLOR_BG, COLOR_BG2, COLOR_BG3, COLOR_PRIMARY, COLOR_SECONDARY
from config import COLOR_ACCENT, COLOR_TEXT, COLOR_TEXT_MUTED, COLOR_SUCCESS


class SettingsWindow(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("⚙️  Ayarlar")
        self.geometry("450x260") # Pencere boyutunu küçülttük
        self.resizable(False, False)
        self.configure(fg_color=COLOR_BG)
        self.grab_set()
        self._settings = load_settings()
        self._build()

    def _build(self):
        ctk.CTkLabel(self, text="⚙️  İndirici Ayarları",
                     font=ctk.CTkFont("Segoe UI", 18, "bold"),
                     text_color=COLOR_ACCENT).pack(pady=(20, 4), padx=24, anchor="w")
        ctk.CTkFrame(self, fg_color=COLOR_PRIMARY, height=2).pack(fill="x", padx=24, pady=(0, 16))

        scroll = ctk.CTkFrame(self, fg_color=COLOR_BG2, corner_radius=12)
        scroll.pack(fill="both", expand=True, padx=16, pady=(0, 12))

        # ── İndirici ──────────────────────────────
        ctk.CTkLabel(scroll, text="Çerez Tarayıcısı (cookies-from-browser)",
                     text_color=COLOR_TEXT_MUTED,
                     font=ctk.CTkFont("Segoe UI", 11)).pack(anchor="w", padx=16, pady=(16, 2))
        
        dl = self._settings.get("downloader", {})
        self._browser_var = tk.StringVar(value=dl.get("cookies_browser", "chrome"))
        
        browser_menu = ctk.CTkOptionMenu(scroll, values=["chrome", "edge", "firefox"],
                                          variable=self._browser_var,
                                          fg_color=COLOR_BG3, button_color=COLOR_PRIMARY,
                                          button_hover_color=COLOR_SECONDARY,
                                          text_color=COLOR_TEXT)
        browser_menu.pack(anchor="w", padx=16, pady=(0, 16))

        # ── Kaydet / İptal ────────────────────────
        btn_f = ctk.CTkFrame(self, fg_color="transparent")
        btn_f.pack(fill="x", padx=16, pady=(0, 16))
        btn_f.columnconfigure((0, 1), weight=1)

        ctk.CTkButton(btn_f, text="💾  Kaydet", height=40, corner_radius=10,
                      fg_color=COLOR_SUCCESS, hover_color="#059669",
                      font=ctk.CTkFont("Segoe UI", 13, "bold"),
                      command=self._save).grid(row=0, column=0, padx=(0, 6), sticky="ew")
        ctk.CTkButton(btn_f, text="İptal", height=40, corner_radius=10,
                      fg_color=COLOR_BG2, hover_color=COLOR_BG3,
                      text_color=COLOR_TEXT_MUTED,
                      command=self.destroy).grid(row=0, column=1, padx=(6, 0), sticky="ew")

    def _save(self):
        s = load_settings()
        if "downloader" not in s:
            s["downloader"] = {}
        s["downloader"]["cookies_browser"] = self._browser_var.get()
        if save_settings(s):
            self.destroy()
