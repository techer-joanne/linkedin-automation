"""
Navigation spécifique pour Skoda ERWIN
"""

from .navigation_base import NavigationBase

class SkodaNavigation(NavigationBase):
    """Navigation pour système Skoda ERWIN"""
    
    async def login(self):
        """Connexion au système Skoda"""
        print("🔑 CONNEXION SKODA")
        
        # Aller à la page de connexion
        await self.page.goto(
            self.config.SKODA_CONFIG['login_url'],
            wait_until="domcontentloaded"
        )
        await self.page.wait_for_timeout(self.config.TIMEOUTS['short'])
        
        # Remplir les identifiants
        username_filled = await self.fill_field(
            ['input[type="text"]'],
            self.config.SKODA_CONFIG['credentials']['username'],
            "Nom d'utilisateur"
        )
        
        password_filled = await self.fill_field(
            ['input[name="password"]'],
            self.config.SKODA_CONFIG['credentials']['password'],
            "Mot de passe"
        )
        
        if not username_filled or not password_filled:
            return False
        
        # Cliquer sur connexion
        login_clicked = await self.click_button(
            ['input[type="submit"]'],
            "Connexion"
        )
        
        if not login_clicked:
            return False
        
        await self.page.wait_for_timeout(self.config.TIMEOUTS['medium'])
        
        # Gérer le disclaimer
        disclaimer_handled = await self.handle_disclaimer()
        if not disclaimer_handled:
            return False
        
        print("✅ CONNEXION RÉUSSIE")
        return True
    
    async def navigate_to_target(self):
        """Navigation vers la recherche VIN et ouverture du module"""
        print("🎯 NAVIGATION VERS MODULE ERWIN")
        
        # Navigation vers recherche VIN
        search_url = f"{self.config.SKODA_CONFIG['login_url']}{self.config.SKODA_CONFIG['vehicle_search_url']}"
        await self.page.goto(search_url, wait_until="domcontentloaded")
        await self.page.wait_for_timeout(self.config.TIMEOUTS['medium'])
        
        # Saisir le VIN
        vin_filled = await self.fill_field(
            [
                'input[name="vin"]',
                'input[class*="testing-vin-search-textbox"]',
                'input[type="text"][name="vin"]'
            ],
            self.config.SKODA_CONFIG['default_vin'],
            "VIN"
        )
        
        if not vin_filled:
            return False
        
        # Valider la recherche
        submit_clicked = await self.click_button(
            self.config.COMMON_SELECTORS['submit_buttons'],
            "Recherche VIN"
        )
        
        if not submit_clicked:
            return False
        
        await self.page.wait_for_timeout(self.config.TIMEOUTS['long'])
        
        # Navigation vers page ERWIN
        await self.page.goto(
            self.config.SKODA_CONFIG['maintenance_url'],
            wait_until="domcontentloaded"
        )
        await self.page.wait_for_timeout(self.config.TIMEOUTS['medium'])
        
        # Attendre et gérer la popup ERWIN
        popup_handled = await self.handle_erwin_popup()
        
        return popup_handled
    
    async def handle_erwin_popup(self):
        """Gérer la popup ERWIN et cliquer sur le module LO"""
        print("🔍 GESTION POPUP ERWIN")
        
        # Attendre l'ouverture de la popup
        await self.page.wait_for_timeout(self.config.TIMEOUTS['medium'])
        
        # Trouver la page avec le contenu ERWIN
        erwin_page = await self.find_erwin_content_page()
        
        if not erwin_page:
            print("⚠️ Page ERWIN non trouvée")
            return False
        
        # Gérer les cookies si nécessaire
        try:
            await erwin_page.click('#bannerAcceptButton')
            print("✅ Cookies acceptés")
            await erwin_page.wait_for_timeout(self.config.TIMEOUTS['medium'])
        except:
            print("⚠️ Pas de bannière cookies")
        
        # Cliquer sur le module LO
        module_opened = await self.open_lo_module(erwin_page)
        
        if module_opened:
            print("🎯 MODULE RUBRIQUES OUVERT")
            print("⚠️ Navigateur maintenu ouvert...")
            input("⏸️ Appuyez sur Entrée pour continuer...")
            return True
        
        return False
    
    async def find_erwin_content_page(self):
        """Trouver la page avec le contenu ERWIN"""
        all_pages = await self.browser_manager.get_all_pages()
        
        for page in all_pages:
            current_url = page.url
            print(f"✅ Page trouvée: {current_url}")
            
            # Chercher la page avec le vrai contenu ERWIN
            if any(pattern in current_url for pattern in [
                "/rp/CSP/Retail/ELSAPRO/Show",
                "/elsaweb/",
                "ButtonBarDiv"
            ]):
                return page
        
        # Si pas trouvée, utiliser la dernière page
        if len(all_pages) > 1:
            return all_pages[-1]
        
        return None
    
    async def open_lo_module(self, erwin_page):
        """Ouvrir le module LO dans la page ERWIN"""
        try:
            # Attendre le ButtonBarDiv
            await erwin_page.wait_for_selector('#ButtonBarDiv', timeout=self.config.TIMEOUTS['medium'])
            print("✅ ButtonBarDiv trouvé")
            
            # Cliquer sur le bouton LO
            button_selector = '#ButtonBarDiv button[id="infomedia.button.LO"]'
            await erwin_page.wait_for_selector(button_selector, timeout=self.config.TIMEOUTS['medium'])
            await erwin_page.click(button_selector)
            print("✅ Bouton LO cliqué")
            
            return True
            
        except Exception as e:
            print(f"⚠️ Échec ButtonBarDiv: {e}")
            
            # Alternative JavaScript
            try:
                await erwin_page.evaluate("viewModule('LO')")
                print("✅ Module LO activé via JavaScript")
                return True
            except Exception as js_e:
                print(f"⚠️ Échec JavaScript: {js_e}")
                return False 