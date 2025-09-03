import asyncio
import os
from dotenv import load_dotenv
from playwright.async_api import async_playwright

# Charger les variables d'environnement
load_dotenv()

# Vérification des valeurs chargées
PL24_ID = os.getenv("PL24_ID")
PL24_USERNAME = os.getenv("PL24_USERNAME")
PL24_PASSWORD = os.getenv("PL24_PASSWORD")

# Vérifier si les variables ont bien été chargées
if not PL24_ID or not PL24_USERNAME or not PL24_PASSWORD:
    raise ValueError("❌ Erreur : Les identifiants ne sont pas correctement chargés depuis .env.")

async def login_automatique():
    """
    Ouvre le navigateur, accède à la page de login, remplit les champs et clique sur le bouton de connexion.
    La page RESTE OUVERTE après exécution.
    """
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()
        
        # Accéder à la page de login
        print("🔄 Chargement de la page de connexion...")
        await page.goto("https://www.partslink24.com/partslink24/user/login.do", wait_until="domcontentloaded")

        # Attendre quelques secondes pour éviter les chargements dynamiques
        await asyncio.sleep(3)

        # Vérifier si un pop-up de cookies existe et le fermer
        try:
            if await page.is_visible("button#acceptCookies"):
                print("🍪 Accepter les cookies...")
                await page.click("button#acceptCookies")
        except:
            print("✅ Pas de pop-up de cookies détecté.")

        # Sélecteurs des champs
        selectors = {
            "id": "input[name='loginId'], input#login-id",
            "username": "input[name='userName'], input#login-name",
            "password": "input[name='password']",
            "login_button": "button#loginButton, input[type='submit']"
        }

        # Vérifier et remplir les champs
        try:
            if await page.is_visible(selectors["id"]):
                await page.fill(selectors["id"], PL24_ID)
            if await page.is_visible(selectors["username"]):
                await page.fill(selectors["username"], PL24_USERNAME)
            if await page.is_visible(selectors["password"]):
                await page.fill(selectors["password"], PL24_PASSWORD)
        except Exception as e:
            print(f"❌ Erreur lors du remplissage des champs : {e}")
            return  # NE PAS fermer la page

        # Vérifier et cliquer sur le bouton de connexion
        try:
            if await page.is_visible(selectors["login_button"]):
                print("✅ Validation du formulaire...")
                await page.click(selectors["login_button"])
            else:
                print("❌ Bouton de connexion introuvable.")
                return  # NE PAS fermer la page
        except Exception as e:
            print(f"❌ Erreur : Impossible de cliquer sur le bouton de connexion : {e}")
            return  # NE PAS fermer la page

        # Ne pas fermer la page - on laisse l'utilisateur inspecter
        print("✅ Connexion tentée, le navigateur reste ouvert.")
        print("🔍 Vous pouvez inspecter la page manuellement.")
        await page.pause()  # **Laisse la page ouverte et active Playwright Inspector**

if __name__ == "__main__":
    asyncio.run(login_automatique())




"""Question si je dois récupérer  l'adresse mail de chaque personne mais pour 
cela il faut allez sur leur site perso donc sortir de LinkedIn et naviguer 
dans le site comment trouver le mail sans forcément  créer un script pour 
chaque adresse mail """














# ----------------------------------------------------------------
# scraper_linkedin_archi_persistent_scroll_v4.py
# 100 % gratuit – Profil Chrome persistant + scroll + sélecteur data-chameleon
# ----------------------------------------------------------------

import asyncio
import os
from dotenv import load_dotenv
import pandas as pd
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError

# ----------------------------------------------------------------
# 1) Chargement des variables d'environnement
# ----------------------------------------------------------------
load_dotenv()
CHROME_PATH      = os.getenv("CHROME_PATH")
CHROME_USER_DATA = os.getenv("CHROME_USER_DATA")

if not CHROME_PATH or not CHROME_USER_DATA:
    raise ValueError("🚨 Erreur : CHROME_PATH et CHROME_USER_DATA doivent être définis dans .env")

# ----------------------------------------------------------------
# 2) Sélecteurs mis à jour
# ----------------------------------------------------------------
WRAPPER_SELECTOR = 'div[data-chameleon-result-urn]'         # chaque carte résultat
LINK_SELECTOR    = 'a[data-test-app-aware-link]'            # lien vers la page Company
# (optionnel) DESCRIPTION_SELECTOR = 'p.artdeco-entity-lockup__subtitle' 

# ----------------------------------------------------------------
# 3) URL de recherche LinkedIn (IDF, architecture)
# ----------------------------------------------------------------
URL_SEARCH = (
    "https://www.linkedin.com/search/results/companies/"
    "?companyHqGeo=%5B%22104246759%22%5D&keywords=architecture"
)

# ----------------------------------------------------------------
# 4) Fonction principale asynchrone
# ----------------------------------------------------------------
async def main():
    async with async_playwright() as p:
        # 4.1) Lancer Chrome avec profil existant
        context = await p.chromium.launch_persistent_context(
            user_data_dir=CHROME_USER_DATA,
            executable_path=CHROME_PATH,
            headless=False
        )
        page = context.pages[0] if context.pages else await context.new_page()

        # 4.2) Aller sur la page de résultats
        await page.goto(URL_SEARCH)
        # Attendre que la première carte soit visible (jusqu'à 45 s)
        try:
            await page.wait_for_selector(WRAPPER_SELECTOR, timeout=45_000)
        except PlaywrightTimeoutError:
            print("⚠️ Timeout sur la première carte, on continue quand même...")

        # 4.3) Scroll pour charger plus de résultats
        for _ in range(6):
            await page.evaluate("window.scrollBy(0, document.body.scrollHeight)")
            await page.wait_for_timeout(1_500)

        # 4.4) Nouvelle attente courte sur le wrapper
        try:
            await page.wait_for_selector(WRAPPER_SELECTOR, timeout=15_000)
        except PlaywrightTimeoutError:
            print("⚠️ Toujours pas de carte après scroll, on poursuit...")

        # 4.5) Récupérer toutes les cartes
        wrappers = await page.query_selector_all(WRAPPER_SELECTOR)
        print(f"ℹ️ {len(wrappers)} cartes trouvées.")

        # 4.6) Extraction des données
        data = []
        seen = set()
        for w in wrappers:
            # a) trouver le lien <a>
            a = await w.query_selector(LINK_SELECTOR)
            if not a:
                continue
            href = (await a.get_attribute("href") or "").split("?")[0]
            name = (await a.inner_text()).strip()

            # b) filtrer doublons
            if href in seen:
                continue
            seen.add(href)

            # c) description – si tu trouves le bon sélecteur, remplace DESCRIPTION_SELECTOR
            #desc_elem = await w.query_selector(DESCRIPTION_SELECTOR)
            #desc = (await desc_elem.inner_text()).strip() if desc_elem else ""
            desc = ""  # à compléter selon ton DOM

            data.append({
                "Nom Entreprise": name,
                "URL Entreprise": href,
                "Description / Secteur": desc,
                "Outil utilisé": "Playwright + data-chameleon-result-urn"
            })

        # 4.7) Sauvegarde en CSV
        df = pd.DataFrame(data)
        df.to_csv("entreprises_architecture_idf.csv", index=False, encoding="utf-8-sig")
        print("✅ Extraction terminée – résultats dans entreprises_architecture_idf.csv")

        # 4.8) Fermer le contexte
        await context.close()

# ----------------------------------------------------------------
# 5) Point d’entrée
# ----------------------------------------------------------------
if __name__ == "__main__":
    asyncio.run(main())
