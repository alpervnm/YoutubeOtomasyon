"""
TikTok Scraper — Login destekli versiyon
"""
import logging
import re
from typing import Callable
from urllib.parse import quote_plus
from utils.helpers import random_sleep
from utils.settings_manager import load_settings
from scraper.base_scraper import BaseScraper
from config import DEFAULT_UA

logger = logging.getLogger(__name__)


class TikTokScraper(BaseScraper):
    PLATFORM = "TikTok"

    def __init__(self, progress_callback: Callable | None = None):
        super().__init__(progress_callback)

    def _get_driver(self):
        import undetected_chromedriver as uc
        opts = uc.ChromeOptions()
        opts.add_argument("--headless=new")
        opts.add_argument("--no-sandbox")
        opts.add_argument("--disable-dev-shm-usage")
        opts.add_argument("--disable-gpu")
        opts.add_argument(f"--user-agent={DEFAULT_UA}")
        opts.add_argument("--window-size=1920,1080")
        opts.add_argument("--lang=tr-TR")
        return uc.Chrome(options=opts, version_main=None)

    def _login(self, driver, username: str, password: str) -> bool:
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        try:
            self._emit("[TikTok] Giriş sayfası açılıyor...")
            driver.get("https://www.tiktok.com/login/phone-or-email/email")
            random_sleep(4, 6)

            wait = WebDriverWait(driver, 20)

            # E-posta/kullanıcı adı alanı
            user_field = wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'input[name="username"], input[type="text"]'))
            )
            user_field.clear()
            user_field.send_keys(username)
            random_sleep(0.8, 1.5)

            pass_field = driver.find_element(By.CSS_SELECTOR, 'input[type="password"]')
            pass_field.clear()
            pass_field.send_keys(password)
            random_sleep(0.8, 1.5)

            # Giriş butonu
            login_btn = driver.find_element(
                By.CSS_SELECTOR,
                'button[data-e2e="login-button"], button[type="submit"]'
            )
            login_btn.click()
            random_sleep(5, 7)

            # Giriş doğrulama
            if "login" not in driver.current_url:
                self._emit("[TikTok] ✅ Giriş başarılı.")
                return True
            else:
                self._emit("[TikTok] ⚠️ Giriş doğrulanamadı (CAPTCHA olabilir).")
                return False
        except Exception as e:
            self._emit(f"[TikTok] ❌ Giriş hatası: {e}")
            return False

    def search(self, query: str, count: int) -> list[dict]:
        self._emit(f"[TikTok] '{query}' için arama başladı...")
        settings = load_settings()
        tt = settings.get("tiktok", {})
        username = tt.get("username", "")
        password = tt.get("password", "")

        try:
            driver = self._get_driver()
        except Exception as e:
            self._emit(f"[TikTok] ❌ Tarayıcı açılamadı: {e}")
            return []

        results = []
        try:
            if username and password:
                self._login(driver, username, password)

            search_url = f"https://www.tiktok.com/search/video?q={quote_plus(query)}"
            self._emit(f"[TikTok] Arama sayfası açılıyor...")
            driver.get(search_url)
            random_sleep(3, 5)

            # Kaydır
            for _ in range(4):
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                random_sleep(1.5, 2.5)

            from selenium.webdriver.common.by import By
            anchors = driver.find_elements(By.CSS_SELECTOR, 'a[href*="/@"][href*="/video/"]')
            seen = set()
            for a in anchors:
                href = a.get_attribute("href") or ""
                if href and href not in seen:
                    seen.add(href)
                    label = a.get_attribute("aria-label") or "TikTok Video"
                    results.append({
                        "url": href,
                        "title": label,
                        "platform": self.PLATFORM,
                        "thumbnail": "",
                    })
                if len(results) >= count:
                    break
        except Exception as e:
            self._emit(f"[TikTok] ❌ Scraping hatası: {e}")
            logger.exception("TikTok scraper hatası")
        finally:
            try:
                driver.quit()
            except Exception:
                pass

        self._emit(f"[TikTok] {len(results)} video bulundu.")
        return results[:count]
