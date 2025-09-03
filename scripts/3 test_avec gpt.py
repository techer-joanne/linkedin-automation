import asyncio
from playwright.async_api import async_playwright

# ==============================
#  CONFIGURATION
# ==============================
LOGIN_URL = "https://skoda.erwin-store.com/erwin"
SEARCH_URL = "https://skoda.erwin-store.com/erwin/showVehicleSearch.do"

CREDENTIALS = {
    "username": "olivierhummel",
    "password": "DEKRA-a-04122024"
}

VIN_NUMBER = "TMBJH9NY6TF020271"

async def click_if_visible(context, selectors, timeout=1500):
    """
    Essaie plusieurs sélecteurs CSS pour cliquer sur le premier visible dans le contexte donné (page ou frame).
    Retourne True si réussi, sinon False.
    """
    for sel in selectors:
        try:
            await context.wait_for_selector(sel, timeout=timeout)
            await context.click(sel)
            print(f"✅ Cliqué sur : {sel}")
            return True
        except Exception:
            continue
    return False

async def remplissage_et_click(page):
    """
    Étape 1 : connexion (remplissage du formulaire et envoi)
    """
    print("🤖 Connexion automatique SKODA")
    await page.goto(LOGIN_URL, wait_until="domcontentloaded")
    await page.wait_for_timeout(2000)
    await page.fill('input[type="text"]', CREDENTIALS["username"])
    print("✅ Champ utilisateur rempli")
    await page.fill('input[name="password"]', CREDENTIALS["password"])
    print("✅ Champ mot de passe rempli")
    await click_if_visible(page, ['input[type="submit"]'], timeout=1500)
    await page.wait_for_timeout(2000)

async def gestion_disclaimer(page):
    """
    Étape 2 : accepter le disclaimer si présent (avec scroll et gestion iframe)
    """
    if "showDisclaimer.do" in page.url:
        print("⏳ Disclaimer détecté, scroll et tentative d'acceptation")
        # Scroller pour afficher le bouton
        await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        await page.wait_for_timeout(1000)
        # Sélecteurs exhaustifs pour accepter le disclaimer
        disclaimer_selectors = [
            'input[type="submit"][value="OK"]',
            'input[type="submit"][value="Ok"]',
            'input[type="submit"]',
            'input[value="OK"]',
            'button[type="submit"]',
            'button:has-text("OK")'
        ]
        # Essayer d'abord dans la page principale
        ok = await click_if_visible(page, disclaimer_selectors, timeout=2000)
        if not ok:
            # Si échec, tenter dans l'iframe de contenu
            frame = page.frame(name="contentFsID") or page.frame(name="contentFs")
            if frame:
                print("🔄 Tentative de clic dans l'iframe contentFsID")
                ok = await click_if_visible(frame, disclaimer_selectors, timeout=2000)
        if not ok:
            print("❌ Bouton OK non trouvé dans disclaimer")
            return False
        # Attendre que la navigation soit terminée
        await page.wait_for_load_state('networkidle')
        await page.wait_for_timeout(2000)
    return True

async def recherche_vin(page):
    """
    Étape 3 : saisie du VIN et validation (à partir de la page de recherche)
    """
    # S'assurer d'être sur la bonne page
    await page.goto(SEARCH_URL, wait_until="domcontentloaded")
    print(f"✅ Recherche chargée : {page.url}")
    await page.wait_for_timeout(2000)

    await page.fill('input[name="vin"]', VIN_NUMBER)
    print(f"✅ VIN saisi : {VIN_NUMBER}")
    await page.wait_for_timeout(1000)
    clicked = await click_if_visible(page, [
        'input[type="submit"]',
        'button[type="submit"]',
        'button:has-text("Rechercher")'
    ], timeout=1500)
    if not clicked:
        print("❌ Bouton recherche VIN introuvable")
        return False
    await page.wait_for_timeout(3000)
    return True

async def ouverture_module_lo(page, context):
    """
    Étape 4 : navigation vers ELSA Pro et ouverture du module LO
    """
    elsapro_url = "https://skoda.erwin-store.com/erwin/showViewElsaPro.do"
    await page.goto(elsapro_url, wait_until="domcontentloaded")
    print(f"✅ ELSA Pro chargé : {page.url}")
    await page.wait_for_timeout(2000)
    popup = context.pages[-1]
    await popup.wait_for_timeout(1500)
    if await click_if_visible(popup, ['#ButtonBarDiv button[id="infomedia.button.LO"]'], timeout=1500):
        print("✅ Module LO ouvert")
        return True
    try:
        await popup.evaluate("viewModule('LO')")
        print("✅ Module LO activé via JS")
        return True
    except Exception:
        print("❌ Impossible d'ouvrir module LO")
        return False

async def auto_login_and_search():
    """Orchestre toutes les étapes"""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False, slow_mo=500)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
        )
        page = await context.new_page()
        try:
            await remplissage_et_click(page)
            if not await gestion_disclaimer(page):
                return "❌ Échec disclaimer"
            if not await recherche_vin(page):
                return "❌ Échec recherche VIN"
            if await ouverture_module_lo(page, context):
                input("⏸️ Appuyez sur Entrée pour fermer le navigateur...")
                return "✅ Succès complet"
            return "❌ Échec module LO"
        except Exception as e:
            print(f"❌ ERREUR : {e}")
            return f"ERREUR : {e}"
        finally:
            await browser.close()


def main():
    """Point d’entrée du script"""
    try:
        result = asyncio.run(auto_login_and_search())
        print(f"\n🎯 Résultat final : {result}")
    except KeyboardInterrupt:
        print("\n⚠️ Interruption utilisateur")

if __name__ == "__main__":
    main()
    
    #ok code bon