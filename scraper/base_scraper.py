"""
Soyut Temel Scraper Sınıfı.
Her platform scraper'ı bu sınıfı miras almalıdır.
"""
import logging
from abc import ABC, abstractmethod
from typing import Callable

logger = logging.getLogger(__name__)


class BaseScraper(ABC):
    """
    Tüm platform scraper'larının uyması gereken arayüz.
    """

    def __init__(self, progress_callback: Callable[[str], None] | None = None):
        """
        Args:
            progress_callback: GUI'ye durum mesajı göndermek için opsiyonel callback.
        """
        self.progress_callback = progress_callback
        self.logger = logging.getLogger(self.__class__.__name__)

    def _emit(self, message: str) -> None:
        """GUI callback'ini veya logger'ı kullanarak mesaj yayar."""
        self.logger.info(message)
        if self.progress_callback:
            self.progress_callback(message)

    @abstractmethod
    def search(self, query: str, count: int) -> list[dict]:
        """
        Platforma özgü arama işlemi.

        Args:
            query: Kullanıcının girdiği arama terimi.
            count: Toplanacak maksimum video sayısı.

        Returns:
            Liste halinde video bilgisi sözlükleri:
            [{"url": str, "title": str, "platform": str, "thumbnail": str}, ...]
        """
        ...
