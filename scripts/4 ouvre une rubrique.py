import asyncio
import csv
import os
from playwright.async_api import async_playwright

# ==============================
#  CONFIGURATION
# ==============================
LOGIN_URL = "https://skoda.erwin-store.com/erwin"
SEARCH_URL = "https://skoda.erwin-store.com/erwin/showVehicleSearch.do"
# URL de la rubrique de travaux LO à extraire
TREE_URL = "https://skoda.erwin-store.com/erwin/rp/elsaweb/ctr/LOButtonsTreeFs?repairGroup=51&buildingGroup=5"

CREDENTIALS = {
    "username": "olivierhummel",
    "password": "DEKRA-a-04122024"
}

VIN_NUMBER = "TMBJH9NY6TF020271"


# ==============================
#  FONCTION GÉNÉRIQUE DE CLIC
# ==============================
async def click_if_visible(context, selectors, timeout=1500):
    """
    Essaie plusieurs sélecteurs CSS pour cliquer sur le premier visible
    dans le contexte donné (page ou frame).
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


# ==============================
#  ÉTAPE 1 : CONNEXION
# ==============================
async def remplissage_et_click(page):
    """
    Remplit le formulaire de connexion et clique sur 'Submit'.
    """
    print("🤖 Connexion automatique SKODA")
    await page.goto(LOGIN_URL, wait_until="domcontentloaded")
    await page.wait_for_timeout(2000)
    # Username
    await page.fill('input[type="text"]', CREDENTIALS["username"])
    print("✅ Champ utilisateur rempli")
    # Password
    await page.fill('input[name="password"]', CREDENTIALS["password"])
    print("✅ Champ mot de passe rempli")
    # Submit
    await click_if_visible(page, ['input[type="submit"]'], timeout=1500)
    await page.wait_for_timeout(2000)


# ==============================
#  ÉTAPE 2 : DISCLAIMER
# ==============================
async def gestion_disclaimer(page):
    """
    Si un disclaimer apparaît, scroll et clique sur 'OK'.
    """
    if "showDisclaimer.do" in page.url:
        print("⏳ Disclaimer détecté, tentative d'acceptation")
        await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        await page.wait_for_timeout(1000)
        disclaimer_selectors = [
            'input[type="submit"][value="OK"]',
            'input[type="submit"]',
            'button[type="submit"]',
            'button:has-text("OK")'
        ]
        ok = await click_if_visible(page, disclaimer_selectors, timeout=2000)
        if not ok:
            frame = page.frame(name="contentFsID") or page.frame(name="contentFs")
            if frame:
                print("🔄 Tentative de clic dans l'iframe")
                ok = await click_if_visible(frame, disclaimer_selectors, timeout=2000)
        if not ok:
            print("❌ Impossible d'accepter le disclaimer")
            return False
        await page.wait_for_load_state('networkidle')
        await page.wait_for_timeout(2000)
    return True


# ==============================
#  ÉTAPE 3 : RECHERCHE VIN
# ==============================
async def recherche_vin(page):
    """
    Recherche du véhicule par VIN.
    """
    await page.goto(SEARCH_URL, wait_until="domcontentloaded")
    print(f"✅ Page de recherche chargée : {page.url}")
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
        print("❌ Bouton Rechercher introuvable")
        return False

    await page.wait_for_timeout(3000)
    return True


# ==============================
#  ÉTAPE 4 : OUVERTURE MODULE LO
# ==============================
async def ouverture_module_lo(page, context):
    """
    Ouvre ELSA Pro puis active le module LO.
    """
    elsapro_url = "https://skoda.erwin-store.com/erwin/showViewElsaPro.do"
    await page.goto(elsapro_url, wait_until="domcontentloaded")
    print(f"✅ ELSA Pro chargé : {page.url}")
    await page.wait_for_timeout(2000)

    popup = context.pages[-1]
    await popup.wait_for_timeout(1500)

    if await click_if_visible(popup, ['#ButtonBarDiv button[id="infomedia.button.LO"]'], timeout=1500):
        print("✅ Module LO ouvert via bouton")
        return True

    try:
        await popup.evaluate("viewModule('LO')")
        print("✅ Module LO activé via JS")
        return True
    except Exception:
        print("❌ Impossible d'ouvrir le module LO")
        return False


# ==============================
#  ÉTAPE 5 : EXTRACTION HIÉRARCHIQUE DE L’ARBORSCENCE LO
# ==============================
async def extraction_rubrique_travaux(context):
    """
    Charge TREE_URL, déplie tous les dossiers et récupère
    la hiérarchie complète de chaque nœud (chemin Parent > Enfant > ...),
    y compris la catégorie principale (Carrosserie etc.).
    """
    print("🔍 Extraction de l’arborescence LO …")
    page = await context.new_page()
    await page.goto(TREE_URL, wait_until="domcontentloaded")
    await page.wait_for_timeout(2000)

    # Déplier tous les nœuds (y compris Carrosserie)
    await page.evaluate("""
      document
        .querySelectorAll('img[onclick^=\"toggleFolder\"]')
        .forEach(img => img.click());
    """)
    await page.wait_for_timeout(1000)
    print("✅ Tous les nœuds dépliés")

    # Construire la hiérarchie complète pour chaque élément
    data = await page.evaluate("""
      Array.from(document.querySelectorAll('#folderROOT li')).map(li => {
        const path = [];
        let cursor = li;
        while (cursor && cursor.id !== 'ROOT') {
          // ':scope > a' sélectionne le lien direct dans le li
          const link = cursor.querySelector(':scope > a');
          if (link) path.unshift(link.innerText.trim());
          cursor = cursor.parentElement.closest('li');
        }
        return path;
      }).filter(path => path.length > 0);
    """)
    print(f"✅ {len(data)} nœuds extraits")

    await page.close()
    return data



# ==============================
#  ORCHESTRATION GLOBALE
# ==============================
async def auto_login_and_search():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False, slow_mo=500)
        context = await browser.new_context(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64)")
        page = await context.new_page()

        try:
            # Connexion et navigation
            await remplissage_et_click(page)
            if not await gestion_disclaimer(page): return "❌ Échec disclaimer"
            if not await recherche_vin(page):     return "❌ Échec recherche VIN"
            if not await ouverture_module_lo(page, context): return "❌ Échec module LO"

            # Identifier la page LO ouverte
            lo_page = context.pages[-1]
            print(f"📄 Page LO détectée : {lo_page.url}")

            # Extraire et sauvegarder l'HTML
            html = await lo_page.content()
            with open("page_LO.html", "w", encoding="utf-8") as f:
                f.write(html)
            print("✅ HTML de la page LO sauvegardé dans 'page_LO.html'")

            #  -- NOUVELLE EXTRACTION : récupérer tous les nœuds sous treeDataForm
            print("🔍 Extraction des nœuds 'treeDataForm' …")
            nodes = await lo_page.evaluate('''
                Array.from(
                  document.querySelectorAll('form[name="treeDataForm"] ul#foldertop > li')
                ).map(li => ({
                  id: li.id,
                  text: li.textContent.trim()
                }));
            ''')
            print(f"✅ {len(nodes)} nœuds trouvés")
            # Sauvegarde dans CSV
            csv_file = "nodes_LO.csv"
            try:
                if os.path.exists(csv_file): os.remove(csv_file)
            except Exception as e:
                print(f"⚠️ Impossible de supprimer ancien {csv_file} : {e}")
            with open(csv_file, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["id", "texte"])
                for node in nodes:
                    writer.writerow([node['id'], node['text']])
            print(f"✅ Nœuds sauvegardés dans '{csv_file}'")

            # Fin du script : on récupère le HTML et les nœuds
            input("⏸️ Appuyez sur Entrée pour fermer le navigateur…")
            return "✅ Succès HTML et nœuds récupérés"

        except Exception as e:
            print(f"❌ ERREUR inattendue : {e}")
            return f"ERREUR : {e}"
        finally:
            await browser.close()


def main():
    try:
        result = asyncio.run(auto_login_and_search())
        print(f"🎯 Résultat final : {result}")
    except KeyboardInterrupt:
        print("⚠️ Interruption utilisateur")


if __name__ == "__main__":
    main()
    try:
        result = asyncio.run(auto_login_and_search())
        print(f"🎯 Résultat final : {result}")
    except KeyboardInterrupt:
        print("⚠️ Interruption utilisateur")


if __name__ == "__main__":
    main()
