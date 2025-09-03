"""
Exemple de création d'une nouvelle navigation
"""

from .navigation_base import NavigationBase
from .config import Config

class ExampleNewNavigation(NavigationBase):
    """Exemple de nouvelle navigation - Template pour nouvelles implémentations"""
    
    def __init__(self, browser_manager, config=None):
        super().__init__(browser_manager, config)
        
        # Configuration spécifique à cette navigation
        self.custom_config = {
            'site_url': "https://example.com",
            'login_credentials': {
                'username': "user",
                'password': "pass"
            },
            'target_page': "/dashboard"
        }
    
    async def login(self):
        """Implémentation de la connexion pour ce site"""
        print("🔑 CONNEXION EXEMPLE")
        
        # Aller à la page de connexion
        await self.page.goto(
            self.custom_config['site_url'],
            wait_until="domcontentloaded"
        )
        
        # Remplir les identifiants
        username_filled = await self.fill_field(
            ['input[name="username"]', 'input[type="email"]'],
            self.custom_config['login_credentials']['username'],
            "Nom d'utilisateur"
        )
        
        password_filled = await self.fill_field(
            ['input[name="password"]', 'input[type="password"]'],
            self.custom_config['login_credentials']['password'],
            "Mot de passe"
        )
        
        if not username_filled or not password_filled:
            return False
        
        # Cliquer sur connexion
        login_clicked = await self.click_button(
            self.config.COMMON_SELECTORS['submit_buttons'],
            "Connexion"
        )
        
        await self.page.wait_for_timeout(self.config.TIMEOUTS['medium'])
        
        print("✅ CONNEXION RÉUSSIE")
        return login_clicked
    
    async def navigate_to_target(self):
        """Navigation vers l'objectif"""
        print("🎯 NAVIGATION VERS PAGE CIBLE")
        
        # Navigation vers la page cible
        target_url = f"{self.custom_config['site_url']}{self.custom_config['target_page']}"
        await self.page.goto(target_url, wait_until="domcontentloaded")
        
        # Attendre que la page se charge
        await self.page.wait_for_timeout(self.config.TIMEOUTS['medium'])
        
        # Vérifier que nous sommes sur la bonne page
        if self.custom_config['target_page'] in self.page.url:
            print("✅ PAGE CIBLE ATTEINTE")
            return True
        else:
            print("⚠️ PAGE CIBLE NON ATTEINTE")
            return False
    
    async def custom_action(self):
        """Action personnalisée spécifique à cette navigation"""
        print("🎯 ACTION PERSONNALISÉE")
        
        # Exemple d'action spécifique
        # Cela peut être n'importe quelle logique métier
        
        try:
            # Exemple : cliquer sur un bouton spécifique
            await self.click_button(
                ['button[class*="custom-button"]'],
                "Bouton personnalisé"
            )
            
            # Exemple : remplir un formulaire
            await self.fill_field(
                ['input[name="search"]'],
                "terme de recherche",
                "Recherche"
            )
            
            return True
            
        except Exception as e:
            print(f"⚠️ Erreur action personnalisée: {e}")
            return False


# Exemple d'utilisation de la nouvelle navigation
async def run_example_navigation():
    """Exécuter l'exemple de navigation"""
    
    from .browser_manager import BrowserManager
    
    async with BrowserManager() as browser_manager:
        # Initialiser la nouvelle navigation
        example_nav = ExampleNewNavigation(browser_manager)
        
        # Exécuter le flux de base
        result = await example_nav.execute_full_flow()
        
        # Exécuter des actions personnalisées
        if "SUCCÈS" in result:
            custom_result = await example_nav.custom_action()
            print(f"Action personnalisée: {'✅ SUCCÈS' if custom_result else '❌ ÉCHEC'}")
        
        return result

if __name__ == "__main__":
    import asyncio
    asyncio.run(run_example_navigation()) 