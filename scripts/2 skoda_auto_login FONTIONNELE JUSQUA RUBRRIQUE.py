import asyncio
from datetime import datetime
from playwright.async_api import async_playwright
import os
from datetime import datetime

# CONFIGURATION
LOGIN_URL = "https://skoda.erwin-store.com/erwin"
VEHICLE_SEARCH_URL = "/erwin/showVehicleSearch.do"

CREDENTIALS = {
    "username": "olivierhummel",
    "password": "DEKRA-a-04122024"
}

async def auto_login_and_vehicle_search():
    """Connexion automatique et accès à la recherche véhicule"""
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False,
            slow_mo=1000,
            args=['--disable-blink-features=AutomationControlled']
        )
        
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        
        page = await context.new_page()
        
        try:
            print("🤖 CONNEXION AUTOMATIQUE SKODA")
            print("=" * 50)
            
            # 1. CONNEXION
            await page.goto(LOGIN_URL, wait_until="domcontentloaded")
            await page.wait_for_timeout(1000)
            
            await page.fill('input[type="text"]', CREDENTIALS["username"])
            print("✅ Utilisateur rempli")
            
            await page.fill('input[name="password"]', CREDENTIALS["password"])
            print("✅ Mot de passe rempli")
            
            await page.click('input[type="submit"]')
            print("✅ Connexion cliqué")
            
            await page.wait_for_timeout(2000)
            
            # 2. TRAITEMENT DISCLAIMER
            if "showDisclaimer.do" in page.url:
                disclaimer_selectors = [
                    'input[type="submit"][value="OK"]',
                    'input[type="submit"][value="Ok"]',
                    'input[type="submit"]',
                    'input[value="OK"]',
                    'button[type="submit"]',
                    'button:has-text("OK")'
                ]
                
                disclaimer_clicked = False
                for selector in disclaimer_selectors:
                    try:
                        await page.wait_for_selector(selector, timeout=1000)
                        await page.click(selector)
                        print(f"✅ Disclaimer accepté via: {selector}")
                        disclaimer_clicked = True
                        break
                    except:
                        print(f"⚠️ Échec disclaimer: {selector}")
                        continue
                
                if not disclaimer_clicked:
                    return "❌ BOUTON OK DISCLAIMER NON TROUVÉ"
                
                await page.wait_for_timeout(3000)
            
            print(f"✅ Page après disclaimer: {page.url}")
            
            # 3. NAVIGATION DIRECTE VERS RECHERCHE VIN
            search_url = "https://skoda.erwin-store.com/erwin/showVehicleSearch.do"
            await page.goto(search_url, wait_until="domcontentloaded")
            await page.wait_for_timeout(3000)
            
            print(f"✅ Navigation directe vers: {search_url}")
            print(f"✅ Page recherche VIN: {page.url}")
            
            # 4. SAISIE ET VALIDATION VIN
            vin_number = "TMBJH9NY6TF020271"
            vin_selectors = [
                'input[name="vin"]',
                'input[class*="testing-vin-search-textbox"]',
                'input[type="text"][name="vin"]'
            ]
            
            vin_filled = False
            for selector in vin_selectors:
                try:
                    await page.wait_for_selector(selector, timeout=1000)
                    await page.fill(selector, vin_number)
                    print(f"✅ VIN saisi: {vin_number} via {selector}")
                    vin_filled = True
                    break
                except:
                    continue
            
            if not vin_filled:
                return "⚠️ CHAMP VIN NON TROUVÉ"
            
            await page.wait_for_timeout(500)
            
            # 5. VALIDATION RECHERCHE VIN
            submit_selectors = [
                'input[type="submit"]',
                'button[type="submit"]',
                'input[value*="Rechercher"]',
                'input[value*="Valider"]',
                'button:has-text("Rechercher")',
                'form input[type="submit"]:first-of-type'
            ]
            
            submit_clicked = False
            for selector in submit_selectors:
                try:
                    await page.wait_for_selector(selector, timeout=2000)
                    await page.click(selector)
                    print(f"✅ Recherche validée via: {selector}")
                    submit_clicked = True
                    break
                except:
                    print(f"⚠️ Échec validation: {selector}")
                    continue
            
            if not submit_clicked:
                return "❌ BOUTON VALIDATION NON TROUVÉ"
            
            await page.wait_for_timeout(6000)
            
            # 6. VÉRIFICATION PAGE CIBLE
            final_url = page.url
            print(f"✅ Page finale: {final_url}")
            
            # Vérifier si on arrive sur une page de résultats ou la page cible
            if "performVehicleSearch.do" in final_url:
                # Navigation directe vers page réparations
                maintenance_url = "https://skoda.erwin-store.com/erwin/showViewElsaPro.do"
                await page.goto(maintenance_url, wait_until="domcontentloaded")
                await page.wait_for_timeout(4000)
                
                final_url = page.url
                print(f"✅ Navigation directe vers: {maintenance_url}")
                print(f"✅ Page finale ERWIN: {final_url}")
                
                if "showViewElsaPro.do" in final_url:
                    print("✅ PAGE ERWIN ACCESSIBLE - ATTENTE POPUP")
                    
                    # Attendre l'ouverture de la popup ERWIN
                    await page.wait_for_timeout(3000)
                    
                    # Récupérer toutes les pages ouvertes (popup comprise)
                    all_pages = context.pages
                    print(f"✅ Nombre de pages ouvertes: {len(all_pages)}")
                    
                    # Chercher la page avec le contenu ERWIN (ButtonBarDiv)
                    erwin_content_page = None
                    for p in all_pages:
                        current_url = p.url
                        print(f"✅ Page trouvée: {current_url}")
                        # Chercher la page avec le vrai contenu ERWIN (pas juste showViewElsaPro)
                        if "/rp/CSP/Retail/ELSAPRO/Show" in current_url or "/elsaweb/" in current_url:
                            erwin_content_page = p
                            print(f"✅ Page contenu ERWIN trouvée: {current_url}")
                            break
                    
                    # Si page contenu trouvée, l'utiliser
                    if erwin_content_page:
                        popup_page = erwin_content_page
                    else:
                        # Sinon utiliser la dernière page ouverte
                        popup_page = all_pages[-1] if len(all_pages) > 1 else page
                        print(f"✅ Utilisation dernière page: {popup_page.url}")
                    
                    # Attendre le chargement complet de la popup
                    await popup_page.wait_for_timeout(2000)
                    
                    # D'abord gérer les cookies dans la popup
                    try:
                        await popup_page.click('#bannerAcceptButton')
                        print("✅ Cookies acceptés dans popup")
                        await popup_page.wait_for_timeout(2000)
                    except:
                        print("⚠️ Pas de bannière cookies ou déjà gérée")
                    
                    # Attendre que le vrai contenu ERWIN se charge
                    await popup_page.wait_for_timeout(3000)
                    
                    # Si nouvelle page s'est ouverte, utiliser la plus récente  
                    updated_pages = context.pages
                    if len(updated_pages) > len(all_pages):
                        popup_page = updated_pages[-1]
                        print(f"✅ Nouvelle popup détectée: {popup_page.url}")
                        await popup_page.wait_for_timeout(2000)
                    
                    # Chercher dans le ButtonBarDiv spécifiquement
                    button_clicked = False
                    try:
                        # Attendre que le ButtonBarDiv soit présent
                        await popup_page.wait_for_selector('#ButtonBarDiv', timeout=5000)
                        print("✅ ButtonBarDiv trouvé")
                        
                        # Chercher le bouton LO dans le ButtonBarDiv
                        button_lo_selector = '#ButtonBarDiv button[id="infomedia.button.LO"]'
                        await popup_page.wait_for_selector(button_lo_selector, timeout=3000)
                        await popup_page.click(button_lo_selector)
                        print("✅ Bouton Rubriques de travaux cliqué dans ButtonBarDiv")
                        button_clicked = True
                        
                    except Exception as e:
                        print(f"⚠️ Échec ButtonBarDiv: {e}")
                        
                        # Alternative : JavaScript direct
                        try:
                            await popup_page.evaluate("viewModule('LO')")
                            print("✅ Module LO activé via JavaScript")
                            button_clicked = True
                        except Exception as js_e:
                            print(f"⚠️ Échec JavaScript: {js_e}")
                            button_clicked = False
                    
                    if button_clicked:
                        await popup_page.wait_for_timeout(3000)
                        final_url_after_click = popup_page.url
                        print(f"✅ MODULE RUBRIQUES OUVERT : {final_url_after_click}")
                        print("🎯 NAVIGATION AUTOMATIQUE TERMINÉE AVEC SUCCÈS")
                        print("⚠️ Navigateur maintenu ouvert pour exploration...")
                        
                        # Pause pour laisser l'utilisateur voir le résultat
                        input("⏸️ Appuyez sur Entrée pour fermer le navigateur...")
                        
                        return "✅ SUCCÈS COMPLET - MODULE RUBRIQUES ACCESSIBLE"
                    else:
                        print("⚠️ Bouton Rubriques non trouvé dans ButtonBarDiv")
                        return "⚠️ POPUP ACCESSIBLE MAIS BOUTON NON TROUVÉ"
                else:
                    return f"✅ SUCCÈS - PAGE: {final_url}"
                
            elif "Show" in final_url or "CSP" in final_url or "Retail" in final_url:
                return "✅ SUCCÈS COMPLET - PAGE CIBLE DIRECTE"
            else:
                return f"✅ SUCCÈS - PAGE VIN: {final_url}"
            
        except Exception as e:
            print(f"❌ ERREUR: {e}")
            return f"ERREUR: {e}"
            
        finally:
            await page.wait_for_timeout(2000)


def main():
    """Script principal"""
    
    try:
        result = asyncio.run(auto_login_and_vehicle_search())
        print(f"\n🎯 RÉSULTAT FINAL: {result}")
        
    except KeyboardInterrupt:
        print("\n⚠️ Interruption utilisateur")
    except Exception as e:
        print(f"❌ Erreur: {e}")

if __name__ == "__main__":
    main() 