"""
Instagram Reels Scraper — Login destekli versiyon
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


class InstagramScraper(BaseScraper):
    PLATFORM = "Instagram"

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
        from selenium.webdriver.common.keys import Keys

        try:
            self._emit("[Instagram] Giriş sayfası yükleniyor...")
            driver.get("https://www.instagram.com/")
            random_sleep(4, 6)

            # Çerez/izin banner'larını kapat
            for xpath in [
                '//button[contains(text(),"Allow")]',
                '//button[contains(text(),"Kabul")]',
                '//button[contains(text(),"Accept")]',
                '//button[contains(text(),"Decline")]',
                '//button[contains(text(),"Reddet")]',
            ]:
                try:
                    driver.find_element(By.XPATH, xpath).click()
                    random_sleep(1, 2)
                    break
                except Exception:
                    pass

            # Giriş sayfasına git
            driver.get("https://www.instagram.com/accounts/login/")
            random_sleep(4, 6)

            # Birden fazla selector dene (Instagram DOM sık değişir)
            user_selectors = [
                (By.NAME, "username"),
                (By.CSS_SELECTOR, "input[name='username']"),
                (By.CSS_SELECTOR, "input[aria-label*='username' i]"),
                (By.CSS_SELECTOR, "input[aria-label*='kullanıcı' i]"),
                (By.CSS_SELECTOR, "input[type='text']"),
            ]

            user_field = None
            wait = WebDriverWait(driver, 20)
            for by, sel in user_selectors:
                try:
                    user_field = wait.until(EC.element_to_be_clickable((by, sel)))
                    break
                except Exception:
                    continue

            if user_field is None:
                self._emit("[Instagram] ❌ Giriş formu bulunamadı (sayfa yapısı değişmiş olabilir).")
                return False

            user_field.click()
            random_sleep(0.5, 1)
            user_field.clear()
            user_field.send_keys(username)
            random_sleep(0.8, 1.5)

            # Şifre alanı
            pass_selectors = [
                (By.NAME, "password"),
                (By.CSS_SELECTOR, "input[name='password']"),
                (By.CSS_SELECTOR, "input[type='password']"),
            ]
            pass_field = None
            for by, sel in pass_selectors:
                try:
                    pass_field = driver.find_element(by, sel)
                    break
                except Exception:
                    continue

            if pass_field is None:
                self._emit("[Instagram] ❌ Şifre alanı bulunamadı.")
                return False

            pass_field.click()
            random_sleep(0.3, 0.8)
            pass_field.send_keys(password)
            random_sleep(0.5, 1)

            # Giriş butonu veya Enter
            try:
                login_btn = driver.find_element(By.CSS_SELECTOR, 'button[type="submit"]')
                login_btn.click()
            except Exception:
                pass_field.send_keys(Keys.RETURN)

            random_sleep(5, 8)

            # Başarı kontrolü: URL artık /login içermemeli
            current = driver.current_url
            if "login" not in current and "accounts" not in current:
                self._emit("[Instagram] ✅ Giriş başarılı.")
                # "Bilgileri Kaydet" popup'ını geç
                for text in ["Not Now", "Şimdi Değil", "Not now", "Şimdi değil"]:
                    try:
                        driver.find_element(By.XPATH, f'//button[contains(text(),"{text}")]').click()
                        random_sleep(1, 2)
                        break
                    except Exception:
                        pass
                return True
            else:
                self._emit(f"[Instagram] ⚠️ Giriş doğrulanamadı (URL: {current}). Hesap bilgilerini kontrol edin.")
                return False

        except Exception as e:
            self._emit(f"[Instagram] ❌ Giriş hatası: {e}")
            logger.exception("Instagram login hatası")
            return False

    def search(self, query: str, count: int) -> list[dict]:
        self._emit(f"[Instagram] '{query}' için arama başladı...")
        settings = load_settings()
        ig = settings.get("instagram", {})
        username = ig.get("username", "")
        password = ig.get("password", "")

        try:
            driver = self._get_driver()
        except Exception as e:
            self._emit(f"[Instagram] ❌ Tarayıcı açılamadı: {e}")
            return []

        results = []
        try:
            logged_in = False
            if username and password:
                logged_in = self._login(driver, username, password)

            # Hashtag araması
            tag = query.replace(" ", "").lower()
            url = f"https://www.instagram.com/explore/tags/{quote_plus(tag)}/"
            self._emit(f"[Instagram] Hashtag sayfası açılıyor: #{tag}")
            driver.get(url)
            random_sleep(3, 5)

            # Sayfayı kaydır
            for _ in range(4):
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                random_sleep(1.5, 2.5)

            from selenium.webdriver.common.by import By
            anchors = driver.find_elements(By.CSS_SELECTOR, 'a[href*="/reel/"]')
            seen = set()
            for a in anchors:
                href = a.get_attribute("href") or ""
                if href and href not in seen:
                    seen.add(href)
                    full = href if href.startswith("http") else f"https://www.instagram.com{href}"
                    results.append({
                        "url": full,
                        "title": f"Instagram Reel — #{tag}",
                        "platform": self.PLATFORM,
                        "thumbnail": "",
                    })
                if len(results) >= count:
                    break
        except Exception as e:
            self._emit(f"[Instagram] ❌ Scraping hatası: {e}")
            logger.exception("Instagram scraper hatası")
        finally:
            try:
                driver.quit()
            except Exception:
                pass

        self._emit(f"[Instagram] {len(results)} Reel bulundu.")
        return results[:count]
