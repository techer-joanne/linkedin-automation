# -*- coding: utf-8 -*-
import asyncio
import os
import re
from dotenv import load_dotenv
from playwright.async_api import async_playwright, TimeoutError

# -----------------------------------------------------------------------------
# 1. Chargement des variables d'environnement (.env)
# -----------------------------------------------------------------------------
# Ajoute dans ton .env :
#   USER_DATA=C:\chemin\vers\ton\profil_playwright
load_dotenv()
USER_DATA = os.getenv("USER_DATA")
if not USER_DATA:
    raise ValueError("🚨 Merci de définir USER_DATA dans ton .env")

# Crée le dossier de profil s'il n'existe pas (profil isolé, propre)
os.makedirs(USER_DATA, exist_ok=True)

# -----------------------------------------------------------------------------
# 2. Mots‐clés en minuscules + regex insensible à la casse
# -----------------------------------------------------------------------------
MOTS_CLES = [
    # "data",
    #"Data",
    #"Data Science", 
    #"Data engineer", 
    # "data engineer", 
    # "data engineering",
    # "data engineers",
    # "big data",
    "vision par ordinateur",
    "Vision par Ordinateur",
    "computer vision",
    "Computer Vision",
    "machine vision",
    "Machine Vision",
    "cheffe",
    "intelligence artificielle",
    "ia", 
    "IA", 
    "Intelligence Artificielle",
    "machine learning",
    "Machine Learning",
    "ML",
    "Deep Learning",
    "deep learning",
    "Responsable IT",
    "IT Manager",
    "it manager",
    "IT Director",
    "it director",
    "lead data scientist",
    "Lead Data Scientist",
    "chef de projet data scientist",
    "Chef de projet data scientist",
    "data scientist",
    "Data Scientist",
    "Lead",
    "AI engineer",
    "AI Engineer",
    "AI engineering",
    "AI Engineering"]
pattern = re.compile(
    r"\b(?:" + "|".join(re.escape(m) for m in MOTS_CLES) + r")\b",
    flags=re.IGNORECASE
)

# -----------------------------------------------------------------------------
# 3. Fonctions utilitaires
# -----------------------------------------------------------------------------
async def defiler(container, iterations=20, pause=0.5):
    """
    Scroll interne pour charger progressivement tous les profils.
    """
    for _ in range(iterations):
        await container.evaluate("c => c.scrollTop = c.scrollHeight")
        await asyncio.sleep(pause)

async def envoyer_invitations(container):
    """
    Parcourt chaque bloc ‘Se connecter’ et clique si le texte matche un mot-clé.
    """
    blocs = container.locator(
        "li:has(button:has-text('Se connecter')), "
        "div:has(button:has-text('Se connecter'))"
    )
    total = 0
    count = await blocs.count()
    print(f"🔍 {count} profils trouvés")
    for i in range(count):
        bloc = blocs.nth(i)
        try:
            await bloc.scroll_into_view_if_needed()
            texte = (await bloc.inner_text()).lower()
            if pattern.search(texte):
                # ← On précise .first pour lever l'ambiguïté
                await bloc.locator("button:has-text('Se connecter')").first.click()
                await asyncio.sleep(1)
                total += 1
                print(f"✅ Invitation #{total} envoyée")
            else:
                print(f"❌ Profil {i+1} ignoré")
        except TimeoutError:
            print(f"⏰ Timeout sur profil {i+1}")
        except Exception as e:
            print(f"❌ Erreur sur profil {i+1} : {e}")
    return total


async def traiter_popups(page):
    """
    Cherche tous les modals de suggestions et y envoie les invitations.
    """
    modals = page.locator(
        "[aria-label*='Personnes que vous connaissez'], "
        "[aria-label*='similaires']"
    )
    total_global = 0
    for i in range(await modals.count()):
        modal = modals.nth(i)
        if not await modal.is_visible(): 
            continue
        if await modal.locator("button:has-text('Se connecter')").count() == 0:
            continue
        print(f"➡️ Modal n°{i+1}")
        await defiler(modal)
        total_global += await envoyer_invitations(modal)
    return total_global

# -----------------------------------------------------------------------------
# 4. Fonction principale
# -----------------------------------------------------------------------------
async def main():
    async with async_playwright() as p:
        # Lancement de Chrome avec profil persistant
        context = await p.chromium.launch_persistent_context(
            user_data_dir=USER_DATA,
            channel="chrome",
            headless=False,
            viewport={"width": 1280, "height": 800}
        )

        # Fermer les onglets superflus
        pages = context.pages
        for pg in pages[1:]:
            await pg.close()
        page = pages[0] if pages else await context.new_page()

        # Navigation vers LinkedIn > Mon réseau
        url = "https://www.linkedin.com/mynetwork/grow/"
        print(f"🔗 Ouverture de {url}")
        await page.goto(url, wait_until="load")
        await asyncio.sleep(3)

        # Si non-connecté, pause pour login manuel via Google
        titre = await page.title()
        if "Sign in" in titre or "S’identifier" in titre:
            print("❗ Connecte-toi manuellement puis appuie sur Entrée…")
            input()
            await page.goto(url, wait_until="load")
            await asyncio.sleep(3)

        # Scroll global pour charger le bouton "Tout afficher"
        for i in range(3):
            print(f"🔄 Scroll global {i+1}/3")
            await page.evaluate("window.scrollBy(0, 1000)")
            await asyncio.sleep(1)

        # Clic sur "Tout afficher"
        bouton = page.locator(
            "button:has-text('Tout afficher'), a:has-text('Tout afficher')"
        ).first
        if await bouton.count():
            print("👉 Clic sur 'Tout afficher'")
            await bouton.click()
            await asyncio.sleep(2)
        else:
            print("❌ Bouton introuvable, on quitte")
            await context.close()
            return

        # Traitement des modals et envoi des invitations
        total = await traiter_popups(page)
        print(f"🎉 Terminé : {total} invitations envoyées")

        await context.close()

if __name__ == "__main__":
    asyncio.run(main())
