"""
Classe de base pour les navigations
"""

from abc import ABC, abstractmethod
from .config import Config

class NavigationBase(ABC):
    """Classe de base pour toutes les navigations"""
    
    def __init__(self, browser_manager, config=None):
        self.browser_manager = browser_manager
        self.page = browser_manager.page
        self.context = browser_manager.context
        self.config = config or Config()
    
    @abstractmethod
    async def login(self):
        """Méthode de connexion à implémenter"""
        pass
    
    @abstractmethod
    async def navigate_to_target(self):
        """Navigation vers l'objectif à implémenter"""
        pass
    
    async def execute_full_flow(self):
        """Exécuter le flux complet"""
        try:
            print("🚀 DÉMARRAGE NAVIGATION")
            print("=" * 50)
            
            # Étape 1: Connexion
            login_result = await self.login()
            if not login_result:
                return "❌ ÉCHEC CONNEXION"
            
            # Étape 2: Navigation cible
            nav_result = await self.navigate_to_target()
            if not nav_result:
                return "❌ ÉCHEC NAVIGATION"
            
            return "✅ SUCCÈS COMPLET"
            
        except Exception as e:
            print(f"❌ ERREUR NAVIGATION: {e}")
            return f"❌ ERREUR: {e}"
    
    # Méthodes utilitaires communes
    async def fill_field(self, selectors, value, description=""):
        """Remplir un champ avec plusieurs sélecteurs possibles"""
        for selector in selectors:
            try:
                await self.page.wait_for_selector(selector, timeout=self.config.TIMEOUTS['short'])
                await self.page.fill(selector, value)
                print(f"✅ {description} rempli via: {selector}")
                return True
            except:
                continue
        
        print(f"⚠️ {description} non trouvé")
        return False
    
    async def click_button(self, selectors, description=""):
        """Cliquer sur un bouton avec plusieurs sélecteurs possibles"""
        for selector in selectors:
            try:
                await self.page.wait_for_selector(selector, timeout=self.config.TIMEOUTS['short'])
                await self.page.click(selector)
                print(f"✅ {description} cliqué via: {selector}")
                return True
            except:
                continue
        
        print(f"⚠️ {description} non trouvé")
        return False
    
    async def wait_for_url_change(self, timeout=5000):
        """Attendre un changement d'URL"""
        initial_url = self.page.url
        
        for _ in range(timeout // 100):
            await self.page.wait_for_timeout(100)
            if self.page.url != initial_url:
                return True
        
        return False
    
    async def handle_disclaimer(self):
        """Gérer les disclaimers standards"""
        if "showDisclaimer.do" in self.page.url:
            return await self.click_button(
                self.config.COMMON_SELECTORS['ok_buttons'],
                "Disclaimer"
            )
        return True 