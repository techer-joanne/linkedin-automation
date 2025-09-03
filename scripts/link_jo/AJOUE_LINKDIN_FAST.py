# -*- coding: utf-8 -*-
"""
Script LinkedIn optimisé pour vitesse maximale
Version ultra-rapide avec délais minimums
"""

import asyncio
import re
import sys
import io
from playwright.async_api import async_playwright, TimeoutError
import logging

# Configurer l'encodage pour Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Configuration du logging - mode INFO seulement
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger(__name__)

# Configuration
USER_DATA = r"C:\Users\joann\AppData\Local\Google\Chrome\User Data\Default"

# Mots-clés ciblés
MOTS_CLES = [
    "data", "Data", "Data Science", "Data engineer",
    "vision par ordinateur", "Vision par Ordinateur", 
    "computer vision", "Computer Vision",
    "machine vision", "Machine Vision", 
    "intelligence artificielle", "ia", "IA", "Intelligence Artificielle",
    "machine learning", "Machine Learning", "ML",
    "Deep Learning", "deep learning",
    "Responsable IT", "IT Manager", "it manager",
    "IT Director", "it director",
    "data scientist", "Data Scientist", 
    "AI engineer", "AI Engineer", 
    "développeur", "Développeur", "Developer", "developer",
    "ingénieur", "Ingénieur", "Engineer", "engineer"
]

# Pattern regex compilé - insensible à la casse
PATTERN = re.compile(r"\b(?:" + "|".join(re.escape(m) for m in MOTS_CLES) + r")\b", re.IGNORECASE)

class LinkedInFastAutomation:
    def __init__(self, page):
        self.page = page
        self.invitations_sent = 0
        
    async def click_tout_afficher(self):
        """Cliquer sur 'Tout afficher' rapidement."""
        logger.info("🔍 Recherche du bouton 'Tout afficher'...")
        
        selectors = [
            "button[aria-label*='Afficher toutes les suggestions']",
            "button:has-text('Tout afficher')"
        ]
        
        for selector in selectors:
            try:
                element = self.page.locator(selector).first
                if await element.count() > 0:
                    logger.info("✅ Bouton 'Tout afficher' trouvé")
                    await element.click()
                    await asyncio.sleep(1.5)  # Attente réduite
                    return True
            except:
                continue
        
        return False
    
    async def wait_for_modal(self):
        """Attendre la modal rapidement."""
        try:
            await self.page.wait_for_selector("dialog[aria-labelledby='dialog-header']", timeout=3000)
            logger.info("✅ Modal chargée")
            return True
        except:
            return False
    
    async def scroll_in_modal_fast(self):
        """Scroll ultra-rapide dans la modal."""
        logger.info("🚀 Scroll rapide dans la modal...")
        
        # Trouver le conteneur
        container = self.page.locator("dialog div[class*='_28f0fec6']").first
        if not await container.count():
            container = self.page.locator("dialog").first
        
        previous_count = 0
        no_change = 0
        
        for i in range(15):  # Max 15 scrolls
            # Compter les boutons
            current_count = await self.page.evaluate("""
                () => {
                    const dialog = document.querySelector('dialog');
                    if (!dialog) return 0;
                    const buttons = dialog.querySelectorAll('button');
                    return Array.from(buttons).filter(btn => 
                        (btn.innerText || '').includes('Se connecter') || 
                        (btn.getAttribute('aria-label') || '').includes('Inviter')
                    ).length;
                }
            """)
            
            if current_count > previous_count:
                logger.info(f"📈 {current_count} profils chargés (+{current_count - previous_count})")
                previous_count = current_count
                no_change = 0
            else:
                no_change += 1
                if no_change >= 3:
                    break
            
            # Scroll rapide
            await container.evaluate("el => el.scrollTop = el.scrollHeight")
            await asyncio.sleep(0.8)  # Attente réduite de 2s à 0.8s
        
        logger.info(f"✅ {current_count} profils total chargés")
        return current_count
    
    async def process_profiles_fast(self):
        """Traiter les profils avec vitesse maximale."""
        logger.info("\n🎯 TRAITEMENT RAPIDE DES PROFILS")
        logger.info("="*50)
        
        # Obtenir tous les boutons en une seule fois
        buttons = await self.page.evaluate_handle("""
            () => {
                const dialog = document.querySelector('dialog');
                if (!dialog) return [];
                
                const buttons = Array.from(dialog.querySelectorAll('button'));
                return buttons.filter(btn => {
                    const text = btn.innerText || '';
                    const aria = btn.getAttribute('aria-label') || '';
                    return text.includes('Se connecter') || aria.includes('Inviter');
                });
            }
        """)
        
        button_count = await self.page.evaluate("btns => btns.length", buttons)
        
        if button_count == 0:
            return 0
        
        logger.info(f"📊 {button_count} profils à traiter")
        invitations_sent = 0
        
        # Traitement par batch de 10 pour optimiser
        batch_size = 10
        
        for batch_start in range(0, button_count, batch_size):
            batch_end = min(batch_start + batch_size, button_count)
            logger.info(f"🔄 Batch {batch_start//batch_size + 1}: profils {batch_start+1} à {batch_end}")
            
            for i in range(batch_start, batch_end):
                try:
                    # Obtenir le bouton
                    button = await self.page.evaluate_handle(f"btns => btns[{i}]", buttons)
                    
                    # Scroll rapide vers le bouton
                    await self.page.evaluate("btn => btn.scrollIntoView({block: 'center'})", button)
                    
                    # Extraction ultra-optimisée du texte
                    profile_text = await self.page.evaluate("""
                        (btn) => {
                            let element = btn;
                            let maxLevels = 8;
                            
                            while (element && maxLevels > 0) {
                                const text = element.innerText || '';
                                if (text.length > 80 && !text.startsWith('Se connecter')) {
                                    return text;
                                }
                                element = element.parentElement;
                                maxLevels--;
                            }
                            return '';
                        }
                    """, button)
                    
                    # Vérification rapide des mots-clés
                    if profile_text and PATTERN.search(profile_text.lower()):
                        logger.info(f"🎯 Profil {i+1}: MATCH trouvé!")
                        
                        # Clic ultra-rapide
                        await self.page.evaluate("btn => btn.click()", button)
                        
                        # Attente minimale pour la modal de confirmation
                        await asyncio.sleep(0.3)  # Réduit de 1s à 0.3s
                        
                        # Confirmation rapide
                        await self.quick_confirm()
                        
                        invitations_sent += 1
                        self.invitations_sent += 1
                        
                        logger.info(f"   ✅ Invitation {invitations_sent} envoyée")
                        
                        # Pause minimale entre invitations
                        await asyncio.sleep(0.5)  # Réduit de 1.5s à 0.5s
                    
                    await button.dispose()
                    
                except Exception as e:
                    logger.debug(f"Erreur profil {i+1}: {e}")
                    continue
            
            # Micro-pause entre les batchs
            if batch_end < button_count:
                await asyncio.sleep(0.2)
        
        await buttons.dispose()
        
        logger.info(f"\n📊 {invitations_sent} invitations envoyées au total")
        return invitations_sent
    
    async def quick_confirm(self):
        """Confirmation ultra-rapide des invitations."""
        try:
            # Chercher et cliquer sur Envoyer en mode rapide
            send_btn = self.page.locator("button:has-text('Envoyer'):visible").last
            if await send_btn.count() > 0:
                await send_btn.click(timeout=1000)  # Timeout court
                await asyncio.sleep(0.2)  # Attente minimale
                return True
            
            # Fermer rapidement si nécessaire
            close_btn = self.page.locator("button[aria-label*='Fermer']:visible").last
            if await close_btn.count() > 0:
                await close_btn.click(timeout=500)
                
        except:
            pass  # Ignorer les erreurs pour la vitesse
        
        return False
    
    async def close_modal(self):
        """Fermeture rapide de la modal."""
        try:
            close_btn = self.page.locator("dialog button[aria-label*='Fermer']").first
            if await close_btn.count() > 0:
                await close_btn.click()
                logger.info("✅ Modal fermée")
            else:
                await self.page.keyboard.press("Escape")
        except:
            pass

async def main():
    """Fonction principale ultra-optimisée."""
    logger.info("\n" + "="*60)
    logger.info("🚀 LINKEDIN FAST AUTOMATION - VERSION ULTRA-RAPIDE")
    logger.info("="*60 + "\n")
    
    async with async_playwright() as p:
        # Configuration optimisée du navigateur
        context = await p.chromium.launch_persistent_context(
            user_data_dir=USER_DATA,
            channel="chrome",
            headless=False,
            viewport={"width": 1280, "height": 900},
            args=[
                "--disable-blink-features=AutomationControlled",
                "--disable-web-security",  # Pour plus de vitesse
                "--disable-dev-shm-usage"
            ]
        )
        
        page = await context.new_page()
        
        # Timeouts courts pour plus de vitesse
        page.set_default_timeout(8000)
        page.set_default_navigation_timeout(20000)
        
        automation = LinkedInFastAutomation(page)
        
        try:
            # Navigation rapide
            url = "https://www.linkedin.com/mynetwork/grow/"
            logger.info(f"📍 Navigation vers LinkedIn...")
            await page.goto(url, wait_until="domcontentloaded")
            await asyncio.sleep(2)  # Réduit de 3s à 2s
            
            # Vérifier la connexion
            title = await page.title()
            if "identifier" in title.lower() or "sign in" in title.lower():
                logger.warning("⚠️ CONNEXION REQUISE")
                input("Connectez-vous et appuyez sur Entrée...")
                await page.goto(url, wait_until="domcontentloaded")
                await asyncio.sleep(2)
            
            # Scroll initial rapide
            logger.info("📜 Scroll initial rapide...")
            for i in range(2):  # Réduit de 3 à 2 scrolls
                await page.evaluate("window.scrollBy(0, 600)")
                await asyncio.sleep(0.5)  # Réduit de 1s à 0.5s
            
            # Ouvrir la modal
            if not await automation.click_tout_afficher():
                logger.error("❌ Modal non ouverte")
                return
            
            if not await automation.wait_for_modal():
                logger.error("❌ Modal non chargée")
                return
            
            # Scroll rapide dans la modal
            total_profiles = await automation.scroll_in_modal_fast()
            
            if total_profiles == 0:
                logger.warning("❌ Aucun profil trouvé")
                return
            
            # Traitement ultra-rapide
            invitations = await automation.process_profiles_fast()
            
            # Fermeture rapide
            await automation.close_modal()
            
            # Résumé final
            logger.info("\n" + "="*60)
            logger.info(f"🎉 TERMINÉ EN MODE RAPIDE: {invitations} invitations")
            logger.info("="*60)
            
        except Exception as e:
            logger.error(f"❌ Erreur: {e}")
            
        finally:
            await page.screenshot(path="linkedin_fast_final.png")
            logger.info("📸 Capture finale")
            
            await asyncio.sleep(2)  # Pause finale réduite
            await context.close()

if __name__ == "__main__":
    asyncio.run(main())