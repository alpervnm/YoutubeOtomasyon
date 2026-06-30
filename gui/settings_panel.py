"""
Ayarlar Penceresi — Instagram/TikTok kimlik bilgileri + indirici seçenekleri.
config.json üzerinden okur/yazar.
"""
import tkinter as tk
import customtkinter as ctk
from utils.settings_manager import load_settings, save_settings
from config import COLOR_BG, COLOR_BG2, COLOR_BG3, COLOR_PRIMARY, COLOR_SECONDARY
from config import COLOR_ACCENT, COLOR_TEXT, COLOR_TEXT_MUTED, COLOR_SUCCESS, COLOR_ERROR


class SettingsWindow(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("⚙️  Ayarlar")
        self.geometry("520x560")
        self.resizable(False, False)
        self.configure(fg_color=COLOR_BG)
        self.grab_set()
        self._settings = load_settings()
        self._build()

    def _build(self):
        ctk.CTkLabel(self, text="⚙️  Hesap & İndirici Ayarları",
                     font=ctk.CTkFont("Segoe UI", 18, "bold"),
                     text_color=COLOR_ACCENT).pack(pady=(20, 4), padx=24, anchor="w")
        ctk.CTkFrame(self, fg_color=COLOR_PRIMARY, height=2).pack(fill="x", padx=24, pady=(0, 16))

        scroll = ctk.CTkScrollableFrame(self, fg_color=COLOR_BG2, corner_radius=12)
        scroll.pack(fill="both", expand=True, padx=16, pady=(0, 12))
        scroll.columnconfigure(0, weight=1)

        # ── Instagram ──────────────────────────────
        self._section(scroll, 0, "◉  Instagram")
        ig = self._settings["instagram"]

        ctk.CTkLabel(scroll, text="Kullanıcı Adı", text_color=COLOR_TEXT_MUTED,
                     font=ctk.CTkFont("Segoe UI", 11)).grid(row=1, column=0, sticky="w", padx=16, pady=(4, 0))
        self._ig_user = ctk.CTkEntry(scroll, placeholder_text="instagram_kullanici",
                                     fg_color=COLOR_BG3, text_color=COLOR_TEXT,
                                     border_color=COLOR_PRIMARY, border_width=2, height=36)
        self._ig_user.insert(0, ig.get("username", ""))
        self._ig_user.grid(row=2, column=0, sticky="ew", padx=16, pady=(2, 6))

        ctk.CTkLabel(scroll, text="Şifre", text_color=COLOR_TEXT_MUTED,
                     font=ctk.CTkFont("Segoe UI", 11)).grid(row=3, column=0, sticky="w", padx=16)
        self._ig_pass = ctk.CTkEntry(scroll, placeholder_text="••••••••", show="•",
                                     fg_color=COLOR_BG3, text_color=COLOR_TEXT,
                                     border_color=COLOR_PRIMARY, border_width=2, height=36)
        self._ig_pass.insert(0, ig.get("password", ""))
        self._ig_pass.grid(row=4, column=0, sticky="ew", padx=16, pady=(2, 12))

        # ── TikTok ────────────────────────────────
        self._section(scroll, 5, "♪  TikTok")
        tt = self._settings["tiktok"]

        ctk.CTkLabel(scroll, text="Kullanıcı Adı", text_color=COLOR_TEXT_MUTED,
                     font=ctk.CTkFont("Segoe UI", 11)).grid(row=6, column=0, sticky="w", padx=16, pady=(4, 0))
        self._tt_user = ctk.CTkEntry(scroll, placeholder_text="tiktok_kullanici",
                                     fg_color=COLOR_BG3, text_color=COLOR_TEXT,
                                     border_color=COLOR_ACCENT, border_width=2, height=36)
        self._tt_user.insert(0, tt.get("username", ""))
        self._tt_user.grid(row=7, column=0, sticky="ew", padx=16, pady=(2, 6))

        ctk.CTkLabel(scroll, text="Şifre", text_color=COLOR_TEXT_MUTED,
                     font=ctk.CTkFont("Segoe UI", 11)).grid(row=8, column=0, sticky="w", padx=16)
        self._tt_pass = ctk.CTkEntry(scroll, placeholder_text="••••••••", show="•",
                                     fg_color=COLOR_BG3, text_color=COLOR_TEXT,
                                     border_color=COLOR_ACCENT, border_width=2, height=36)
        self._tt_pass.insert(0, tt.get("password", ""))
        self._tt_pass.grid(row=9, column=0, sticky="ew", padx=16, pady=(2, 12))

        # ── İndirici ──────────────────────────────
        self._section(scroll, 10, "⬇️  İndirici Ayarları")
        dl = self._settings["downloader"]

        ctk.CTkLabel(scroll, text="Çerez Tarayıcısı (cookies-from-browser)",
                     text_color=COLOR_TEXT_MUTED,
                     font=ctk.CTkFont("Segoe UI", 11)).grid(row=11, column=0, sticky="w", padx=16, pady=(4, 0))
        self._browser_var = tk.StringVar(value=dl.get("cookies_browser", "chrome"))
        browser_menu = ctk.CTkOptionMenu(scroll, values=["chrome", "edge", "firefox"],
                                          variable=self._browser_var,
                                          fg_color=COLOR_BG3, button_color=COLOR_PRIMARY,
                                          button_hover_color=COLOR_SECONDARY,
                                          text_color=COLOR_TEXT)
        browser_menu.grid(row=12, column=0, sticky="w", padx=16, pady=(2, 16))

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

    def _section(self, parent, row, title):
        ctk.CTkLabel(parent, text=title,
                     font=ctk.CTkFont("Segoe UI", 13, "bold"),
                     text_color=COLOR_TEXT).grid(row=row, column=0, sticky="w", padx=16, pady=(12, 2))

    def _save(self):
        s = load_settings()
        s["instagram"]["username"] = self._ig_user.get().strip()
        s["instagram"]["password"] = self._ig_pass.get()
        s["instagram"]["enabled"] = bool(s["instagram"]["username"])
        s["tiktok"]["username"] = self._tt_user.get().strip()
        s["tiktok"]["password"] = self._tt_pass.get()
        s["tiktok"]["enabled"] = bool(s["tiktok"]["username"])
        s["downloader"]["cookies_browser"] = self._browser_var.get()
        if save_settings(s):
            self.destroy()
