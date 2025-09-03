"""
Gestionnaire de navigateur réutilisable
"""

from playwright.async_api import async_playwright
from .config import Config

class BrowserManager:
    """Gestionnaire de navigateur avec configuration centralisée"""
    
    def __init__(self, config=None):
        self.config = config or Config.BROWSER_CONFIG
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None
    
    async def __aenter__(self):
        """Initialisation du contexte async"""
        self.playwright = await async_playwright().start()
        
        self.browser = await self.playwright.chromium.launch(
            headless=self.config['headless'],
            slow_mo=self.config['slow_mo'],
            args=self.config['args']
        )
        
        self.context = await self.browser.new_context(
            user_agent=self.config['user_agent']
        )
        
        self.page = await self.context.new_page()
        
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Nettoyage du contexte async"""
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
    
    async def new_page(self):
        """Créer une nouvelle page"""
        return await self.context.new_page()
    
    async def get_all_pages(self):
        """Récupérer toutes les pages ouvertes"""
        return self.context.pages
    
    async def wait_for_popup(self, timeout=5000):
        """Attendre l'ouverture d'une popup"""
        initial_pages = len(self.context.pages)
        
        for _ in range(timeout // 100):
            await self.page.wait_for_timeout(100)
            current_pages = len(self.context.pages)
            if current_pages > initial_pages:
                return self.context.pages[-1]
        
        return None
    
    async def find_page_by_url_pattern(self, pattern):
        """Trouver une page par motif d'URL"""
        for page in self.context.pages:
            if pattern in page.url:
                return page
        return None 