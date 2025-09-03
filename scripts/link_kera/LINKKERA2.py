import asyncio
import os
from dotenv import load_dotenv
from playwright.async_api import async_playwright, TimeoutError

# --- 1. Chargement des variables d'environnement (.env) ---
load_dotenv()
CHROME_PATH      = os.getenv("CHROME_PATH")
CHROME_USER_DATA = os.getenv("CHROME_USER_DATA")

# --- 2. Liste des mots-clés (on compare en minuscules) ---
MOTS_CLES = [mot.lower() for mot in [
   "DGA",
    "dga",
    "DRH",
    "drh",
    "Directeur",
    "direction",
    "Directrice",
    "Directrice Générale Adjoint",
    "Directeur Général Adjoint",
    "Directeur Général",
    "Directrice Générale",
    "Directeur des ressources humaines",    
    "Directeur des Ressources Humaines",
    "Directrice des ressources humaines", 
    "Directrice des Ressources Humaines",
    "Directrice Ressources Humaines",
    "Directrice Ressources Humaines",
    "Responsable des ressources humaines",
    "Responsable des Ressources Humaines",
    "Responsable de paie",
    "Responsable de Paie",
    "Gestionnaire carrière paie",
    "Cordinnateur ressources humaines",
    "Coordinateur de paie",
    "Responsable des Ressources Humaines",
    "Juriste ressources humaines",
    "Juriste RH",
    "Juriste",
    "coordinateur carrière paie",
    "Coordinateur de Paie",
    "Coordinatrice de Paie", 
    "Responsable de Paie",
    "Responsable des Paies",
    "Responsable Carrière Paie",
    "Responsable Carrière Paies",   
    "Gestionnaire carrière paie",
    "Gestionnaire Carrière Paies",
    "Gestionnaire carrières paies",
    "Gestionnaire de Carrière Paie",
    "Gestionnaire de carrière paie",        
    "Gestionnaire de Carrière Paie",
    "Gestionnaire retraite", 
    "Gestionnaire santé",
    "gestionnaire santé",
]]



# --- 3. Paramètres de délais & sécurité ---
TIMEOUT_NAV   = 20_000   # temps max pour page.goto (ms)
PAUSE_AFTER   = 5        # pause après navigation (s)
PAUSE_SCROLL  = 0.5      # pause entre scrolls dans le modal (s)
SCROLL_ITERS  = 30       # nombre de scrolls “par page” dans le modal
PAUSE_CLICK   = 2        # pause après chaque clic “Se connecter” (s)
MAX_INVITES   = 100      # sécurité maxi d’invitations

async def safe_goto(page, url: str) -> bool:
    """
    Navigue vers l'URL, d'abord en DOMContentLoaded puis en LOAD si timeout.
    """
    try:
        await page.goto(url, wait_until="domcontentloaded", timeout=TIMEOUT_NAV)
    except TimeoutError:
        print("⚠️ Timeout sur domcontentloaded, réessaie en load…")
        try:
            await page.goto(url, wait_until="load", timeout=TIMEOUT_NAV)
        except TimeoutError:
            print("❌ Échec de la navigation après deux tentatives.")
            return False
    await asyncio.sleep(PAUSE_AFTER)
    return True

async def scroll_modal(modal_locator):
    """
    Scroll “par page” dans le modal pour charger tous les profils.
    """
    print("⏬ Début du scroll dans le modal…")
    for i in range(1, SCROLL_ITERS + 1):
        await modal_locator.evaluate("m => m.scrollBy(0, m.clientHeight)")
        print(f"  🔄 Scroll #{i}/{SCROLL_ITERS}")
        await asyncio.sleep(PAUSE_SCROLL)
    print("✅ Scroll terminé, contenus chargés.")

async def send_invitations(modal_locator) -> int:
    """
    Parcourt chaque bloc de profil du modal : 
    - liste et compte les mots-clés trouvés,
    - clique sur le bouton “Se connecter” si besoin.
    """
    invites_sent = 0

    # --- Initialisation du compteur de mots-clés ---
    compteur = {mot: 0 for mot in MOTS_CLES}

    # Sélection des blocs de profils contenant “Se connecter”
    blocs = modal_locator.locator(
        "li:has(button:has-text('Se connecter')), div:has(button:has-text('Se connecter'))"
    )
    total_blocs = await blocs.count()
    print(f"🔍 {total_blocs} blocs de profils détectés.")

    for i in range(total_blocs):
        bloc = blocs.nth(i)
        try:
            await bloc.scroll_into_view_if_needed()
            await asyncio.sleep(0.2)

            # On récupère le texte complet du bloc
            textes = await bloc.all_inner_texts()
            contenu = " ".join(textes).lower()

            # --- Détection de *tous* les mots-clés présents ---
            mots_trouves = [mot for mot in MOTS_CLES if mot in contenu]
            if mots_trouves:
                print(f"📌 Bloc #{i+1} : mots-clés trouvés → {mots_trouves}")
                # On incrémente le compteur pour chacun
                for mot in mots_trouves:
                    compteur[mot] += 1

                # ... puis votre logique de clic si vous voulez envoyer l’invitation :
                bouton = bloc.locator("button:has-text('Se connecter')").first
                await bouton.click(timeout=5000)
                await asyncio.sleep(PAUSE_CLICK)
                invites_sent += 1
                print(f"✅ Invitation #{invites_sent} envoyée.")

                # Optionnel : gestion de la limite LinkedIn...
                alertes = await modal_locator.locator("div[role='alert']").all_inner_texts()
                if any("limite" in a.lower() for a in alertes):
                    print("⚠️ Limite LinkedIn détectée, arrêt.")
                    break
            else:
                print(f"⚪ Bloc #{i+1} : aucun mot-clé.")

        except Exception as e:
            print(f"❌ Erreur sur bloc #{i+1} : {e}")

        await asyncio.sleep(0.5)

    # --- Affichage du récapitulatif ---
    print("\n🗒️ Récapitulatif des mots-clés détectés :")
    for mot, count in compteur.items():
        if count:
            print(f"   • '{mot}' trouvé {count} fois")

    return invites_sent


async def handle_modal(page) -> int:
    """
    1. Attend le <dialog> des suggestions  
    2. Le scroll  
    3. Envoie les invitations  
    """
    modal_locator = page.locator("dialog[aria-label*='Personnes que vous connaissez']").first
    try:
        await modal_locator.wait_for(state="visible", timeout=15_000)
        print("✅ Modal visible.")
    except TimeoutError:
        print("❌ Modal introuvable après 15s.")
        return 0

    await scroll_modal(modal_locator)
    return await send_invitations(modal_locator)

async def main():
    """
    1. Lance le navigateur  
    2. Navigue vers LinkedIn Grow  
    3. Clique “Tout afficher”  
    4. Traite le modal et envoie les invitations  
    """
    async with async_playwright() as p:
        if CHROME_PATH and CHROME_USER_DATA:
            browser = await p.chromium.launch_persistent_context(
                user_data_dir=CHROME_USER_DATA,
                executable_path=CHROME_PATH,
                headless=False
            )
            page = await browser.new_page()
        else:
            browser = await p.chromium.launch(headless=False)
            page = await browser.new_page()

        # Masquer le webdriver pour moins de détection
        await page.evaluate("""() => {
            Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
        }""")

        url = "https://www.linkedin.com/mynetwork/grow/"
        print(f"Ouverture de {url}")
        if not await safe_goto(page, url):
            await browser.close()
            return

        # Clic sur “Tout afficher” (premier)
        try:
            await page.click("button:has-text('Tout afficher')", timeout=10_000)
            print("✅ ‘Tout afficher’ cliqué.")
            await asyncio.sleep(3)
        except TimeoutError:
            print("⚠️ Bouton ‘Tout afficher’ non trouvé ou délai trop court.")

        # Traitement du modal
        total = await handle_modal(page)
        print(f"🎉 Terminé : {total} invitations envoyées au total.")

        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
