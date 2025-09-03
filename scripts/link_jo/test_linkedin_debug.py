# -*- coding: utf-8 -*-
"""
Script de test et debug pour LinkedIn avec Playwright
Utilise le MCP pour analyser les éléments de la page
"""

import asyncio
import sys
import io
from playwright.async_api import async_playwright
import json

# Configurer l'encodage pour Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

USER_DATA = r"C:\Users\joann\AppData\Local\Google\Chrome\User Data\Default"

async def analyze_page_structure(page):
    """Analyser la structure de la page pour identifier les bons sélecteurs."""
    
    print("\n" + "="*60)
    print("ANALYSE DE LA STRUCTURE DE LA PAGE LINKEDIN")
    print("="*60 + "\n")
    
    # 1. Analyser les boutons "Se connecter"
    print("📌 ANALYSE DES BOUTONS 'SE CONNECTER'")
    print("-" * 40)
    
    button_selectors = [
        "button:has-text('Se connecter')",
        "button span:text-is('Se connecter')",
        "button[aria-label*='Inviter']",
        "button.invitation-card__action-btn",
        "button.artdeco-button--secondary",
        "button[data-control-name*='invite']"
    ]
    
    for selector in button_selectors:
        try:
            count = await page.locator(selector).count()
            if count > 0:
                print(f"✅ {selector}")
                print(f"   → {count} éléments trouvés")
                
                # Analyser le premier bouton
                first_button = page.locator(selector).first
                if await first_button.count() > 0:
                    # Obtenir les attributs
                    attrs = await first_button.evaluate("""
                        element => {
                            return {
                                class: element.className,
                                id: element.id,
                                ariaLabel: element.getAttribute('aria-label'),
                                dataControlName: element.getAttribute('data-control-name'),
                                isVisible: element.offsetParent !== null,
                                text: element.innerText
                            }
                        }
                    """)
                    print(f"   → Attributs: {json.dumps(attrs, indent=6)}")
            else:
                print(f"❌ {selector} - 0 éléments")
        except Exception as e:
            print(f"⚠️ {selector} - Erreur: {str(e)}")
    
    # 2. Analyser les conteneurs de modal
    print("\n📌 ANALYSE DES CONTENEURS SCROLLABLES")
    print("-" * 40)
    
    modal_selectors = [
        ".scaffold-layout__list-detail-inner",
        ".artdeco-modal__content",
        ".mn-community-summary__list-container",
        ".mn-pymk-list__cards-container",
        ".scaffold-layout__main",
        "[role='dialog']",
        "[data-test-modal]"
    ]
    
    for selector in modal_selectors:
        try:
            elements = page.locator(selector)
            count = await elements.count()
            if count > 0:
                print(f"✅ {selector}")
                print(f"   → {count} éléments trouvés")
                
                # Vérifier si scrollable
                for i in range(min(count, 2)):
                    element = elements.nth(i)
                    scroll_info = await element.evaluate("""
                        element => {
                            const style = window.getComputedStyle(element);
                            return {
                                overflow: style.overflow,
                                overflowY: style.overflowY,
                                scrollHeight: element.scrollHeight,
                                clientHeight: element.clientHeight,
                                isScrollable: element.scrollHeight > element.clientHeight
                            }
                        }
                    """)
                    if scroll_info['isScrollable']:
                        print(f"   → ✅ Élément #{i+1} est SCROLLABLE")
                        print(f"      Height: {scroll_info['scrollHeight']}px / Client: {scroll_info['clientHeight']}px")
            else:
                print(f"❌ {selector} - 0 éléments")
        except Exception as e:
            print(f"⚠️ {selector} - Erreur: {str(e)}")
    
    # 3. Analyser les cartes de profil
    print("\n📌 ANALYSE DES CARTES DE PROFIL")
    print("-" * 40)
    
    profile_selectors = [
        "li.reusable-search__result-container",
        "div.entity-result",
        "div.invitation-card",
        "article.artdeco-card",
        "div.discover-person-card"
    ]
    
    for selector in profile_selectors:
        try:
            count = await page.locator(selector).count()
            if count > 0:
                print(f"✅ {selector}")
                print(f"   → {count} profils trouvés")
                
                # Analyser la structure du premier profil
                first_profile = page.locator(selector).first
                if await first_profile.count() > 0:
                    structure = await first_profile.evaluate("""
                        element => {
                            const buttons = element.querySelectorAll('button');
                            const texts = element.querySelectorAll('.entity-result__title-text, .discover-person-card__name');
                            return {
                                hasButtons: buttons.length,
                                buttonTexts: Array.from(buttons).map(b => b.innerText).filter(t => t),
                                hasProfileText: texts.length > 0
                            }
                        }
                    """)
                    print(f"   → Structure: {json.dumps(structure, indent=6)}")
        except Exception as e:
            print(f"⚠️ {selector} - Erreur: {str(e)}")
    
    # 4. Vérifier la présence de lazy loading
    print("\n📌 DETECTION DU LAZY LOADING")
    print("-" * 40)
    
    lazy_indicators = [
        ".artdeco-spinner",
        ".loading",
        "[class*='skeleton']",
        "[class*='shimmer']",
        ".lazy-loader"
    ]
    
    for selector in lazy_indicators:
        try:
            count = await page.locator(selector).count()
            if count > 0:
                print(f"✅ {selector} - Indicateur de lazy loading détecté ({count})")
        except:
            pass
    
    # 5. Analyser l'état du scroll
    print("\n📌 ÉTAT DU SCROLL DE LA PAGE")
    print("-" * 40)
    
    scroll_info = await page.evaluate("""
        () => {
            return {
                windowHeight: window.innerHeight,
                documentHeight: document.documentElement.scrollHeight,
                scrollTop: window.pageYOffset || document.documentElement.scrollTop,
                isScrollable: document.documentElement.scrollHeight > window.innerHeight,
                scrollPercentage: ((window.pageYOffset || document.documentElement.scrollTop) / 
                                  (document.documentElement.scrollHeight - window.innerHeight)) * 100
            }
        }
    """)
    
    print(f"Window Height: {scroll_info['windowHeight']}px")
    print(f"Document Height: {scroll_info['documentHeight']}px")
    print(f"Current Scroll: {scroll_info['scrollTop']}px ({scroll_info['scrollPercentage']:.1f}%)")
    print(f"Page Scrollable: {'✅ OUI' if scroll_info['isScrollable'] else '❌ NON'}")

async def test_scroll_behavior(page):
    """Tester le comportement du scroll et du lazy loading."""
    
    print("\n" + "="*60)
    print("TEST DU COMPORTEMENT DE SCROLL")
    print("="*60 + "\n")
    
    initial_buttons = await page.locator("button:has-text('Se connecter')").count()
    print(f"📊 Boutons initiaux: {initial_buttons}")
    
    # Test de différentes méthodes de scroll
    scroll_methods = [
        {
            "name": "Smooth Scroll",
            "code": "window.scrollTo({ top: document.body.scrollHeight, behavior: 'smooth' })"
        },
        {
            "name": "Instant Scroll", 
            "code": "window.scrollTo(0, document.body.scrollHeight)"
        },
        {
            "name": "Incremental Scroll",
            "code": "window.scrollBy(0, 1000)"
        }
    ]
    
    for method in scroll_methods:
        print(f"\n🔄 Test: {method['name']}")
        print("-" * 30)
        
        # Effectuer le scroll
        await page.evaluate(method['code'])
        
        # Attendre le chargement
        await asyncio.sleep(2)
        
        # Compter les nouveaux boutons
        new_count = await page.locator("button:has-text('Se connecter')").count()
        print(f"   Boutons après scroll: {new_count}")
        
        if new_count > initial_buttons:
            print(f"   ✅ Nouveaux éléments chargés: +{new_count - initial_buttons}")
            initial_buttons = new_count
        else:
            print(f"   ❌ Aucun nouvel élément")

async def test_button_interaction(page):
    """Tester l'interaction avec les boutons."""
    
    print("\n" + "="*60)
    print("TEST D'INTERACTION AVEC LES BOUTONS")
    print("="*60 + "\n")
    
    buttons = page.locator("button:has-text('Se connecter')")
    count = await buttons.count()
    
    if count == 0:
        print("❌ Aucun bouton 'Se connecter' trouvé")
        return
    
    print(f"📊 {count} boutons trouvés, test du premier...")
    
    # Tester le premier bouton
    first_button = buttons.first
    
    # Obtenir les informations sur le bouton
    button_info = await first_button.evaluate("""
        element => {
            const rect = element.getBoundingClientRect();
            return {
                isVisible: element.offsetParent !== null,
                isEnabled: !element.disabled,
                position: { x: rect.x, y: rect.y },
                size: { width: rect.width, height: rect.height },
                inViewport: rect.top >= 0 && rect.bottom <= window.innerHeight
            }
        }
    """)
    
    print(f"📍 Information du bouton:")
    print(f"   Visible: {'✅' if button_info['isVisible'] else '❌'}")
    print(f"   Activé: {'✅' if button_info['isEnabled'] else '❌'}")
    print(f"   Dans le viewport: {'✅' if button_info['inViewport'] else '❌'}")
    print(f"   Position: ({button_info['position']['x']}, {button_info['position']['y']})")
    print(f"   Taille: {button_info['size']['width']}x{button_info['size']['height']}")
    
    # Si pas dans le viewport, scroller
    if not button_info['inViewport']:
        print("\n🔄 Scroll vers le bouton...")
        await first_button.scroll_into_view_if_needed()
        await asyncio.sleep(1)

async def main():
    """Fonction principale de test."""
    async with async_playwright() as p:
        print("\n🚀 DÉMARRAGE DU DEBUG LINKEDIN")
        print("="*60)
        
        # Lancement du navigateur
        context = await p.chromium.launch_persistent_context(
            user_data_dir=USER_DATA,
            channel="chrome",
            headless=False,
            viewport={"width": 1280, "height": 800}
        )
        
        page = await context.new_page()
        
        # Navigation
        url = "https://www.linkedin.com/mynetwork/grow/"
        print(f"\n🔗 Navigation vers: {url}")
        await page.goto(url, wait_until="domcontentloaded")
        await asyncio.sleep(3)
        
        # Vérifier la connexion
        titre = await page.title()
        print(f"📄 Titre de la page: {titre}")
        
        if "identifier" in titre.lower() or "sign in" in titre.lower():
            print("\n⚠️ CONNEXION REQUISE")
            input("Connectez-vous manuellement puis appuyez sur Entrée...")
            await page.goto(url, wait_until="domcontentloaded")
            await asyncio.sleep(3)
        
        # Exécuter les tests
        await analyze_page_structure(page)
        await test_scroll_behavior(page)
        await test_button_interaction(page)
        
        # Capture d'écran finale
        await page.screenshot(path="debug_analysis.png", full_page=True)
        print("\n📸 Capture d'écran sauvegardée: debug_analysis.png")
        
        print("\n✅ ANALYSE TERMINÉE")
        print("="*60)
        
        # Garder ouvert pour inspection manuelle
        input("\nAppuyez sur Entrée pour fermer le navigateur...")
        
        await context.close()

if __name__ == "__main__":
    asyncio.run(main())