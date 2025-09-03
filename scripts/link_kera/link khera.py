import asyncio
import os
from dotenv import load_dotenv
from playwright.async_api import async_playwright, TimeoutError

# Chargement des variables d'environnement depuis le fichier .env
load_dotenv()

# Récupération du chemin vers l'exécutable Chrome et du dossier du profil utilisateur
CHROME_PATH = os.getenv("CHROME_PATH")
CHROME_USER_DATA = os.getenv("CHROME_USER_DATA")

# Vérification de la présence des variables d'environnement
if not CHROME_PATH or not CHROME_USER_DATA:
    raise ValueError("🚨 Erreur : Vérifie que CHROME_PATH et CHROME_USER_DATA sont définis dans le fichier .env")

# Définition de la liste des mots-clés pour filtrer les profils
# Correction de l'orthographe ("ressources") et ajout de variantes
MOTS_CLES = [
    "DGA",
    "dga",
    "DRH",
    "drh",
    "Directeur",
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
]

async def defiler_modal(modal, iterations=30, pause=1):
    """
    Effectue un défilement dans le modal afin de charger l'ensemble du contenu.

    :param modal: l'élément modal à défiler
    :param iterations: nombre d'itérations de scroll
    :param pause: temps d'attente entre chaque itération
    :return: le modal après le défilement complet
    """
    print("✅ Début du défilement dans le modal...")
    for i in range(iterations):
        # On met à jour la propriété scrollTop pour atteindre le bas du contenu
        await modal.evaluate("modal => modal.scrollTop = modal.scrollHeight")
        print(f"🔄 Itération de scroll {i+1}")
        await asyncio.sleep(pause)
    return modal

async def envoyer_invitations_dans_modal(modal):
    """
    Parcourt les blocs de profils présents dans le modal et envoie une invitation
    uniquement si le texte du profil contient l'un des mots-clés.

    :param modal: l'élément modal contenant les profils
    :return: le nombre d'invitations envoyées
    """
    # Sélectionne les blocs contenant un bouton "Se connecter"
    blocs_profils = modal.locator("li:has(button:has-text('Se connecter')), div:has(button:has-text('Se connecter'))")
    nb_blocs = await blocs_profils.count()
    print(f"🔍 {nb_blocs} blocs de profils détectés dans le modal.")

    invitations_envoyees = 0

    for i in range(nb_blocs):
        bloc = blocs_profils.nth(i)
        try:
            # On fait défiler jusqu'au bloc pour s'assurer qu'il est visible
            await bloc.scroll_into_view_if_needed()

            # Récupération de tout le texte du bloc (toutes les balises imbriquées)
            textes = await bloc.all_inner_texts()
            texte_profil = " ".join(textes)

            # Debug : afficher le texte complet pour vérifier qu'on y voit bien le titre
            print(f"--- Bloc n°{i+1} ---")
            print(texte_profil)
            print("-------------------")

            # Comparaison du texte du profil avec la liste des mots-clés (en minuscules)
            if any(mot.lower() in texte_profil.lower() for mot in MOTS_CLES):
                # On clique sur le bouton "Se connecter"
                bouton_connecter = bloc.locator("button:has-text('Se connecter')").first
                await bouton_connecter.click(timeout=5000)
                await asyncio.sleep(2)  # Pause pour laisser LinkedIn traiter l'invitation

                # Vérification de la présence d'un message d'erreur
                erreur_locator = modal.locator("div[role='alert']:has-text('n’a pas été envoyée')")
                if await erreur_locator.count() > 0:
                    print("❌ Invitation refusée ou limite atteinte, arrêt de la boucle.")
                    break

                invitations_envoyees += 1
                print(f"✅ Invitation envoyée ({invitations_envoyees}/{nb_blocs}).")
                await asyncio.sleep(3)
            else:
                print(f"❌ Bloc {i+1} ignoré (pas de mot-clé détecté).")

        except TimeoutError:
            print(f"⏰ Timeout pour le bloc {i+1}.")
        except Exception as e:
            print(f"❌ Erreur pour le bloc {i+1} : {e}")

    return invitations_envoyees

async def traiter_modale(page):
    """
    Recherche et sélectionne le modal le plus pertinent parmi plusieurs <dialog>
    dont l'attribut aria-label contient "Personnes que vous connaissez".

    Pour cela, on effectue un défilement de la page et on vérifie successivement
    que le modal est visible et qu'il contient un bouton "Se connecter".

    :param page: la page actuellement affichée par Playwright
    :return: le nombre d'invitations envoyées depuis le modal sélectionné
    """
    modal = None
    # On tente plusieurs fois de trouver le bon modal
    for attempt in range(10):
        # Défilement de la page pour déclencher l'apparition des modals
        await page.evaluate("window.scrollBy(0, 100)")
        modals = page.locator("dialog[aria-label*='Personnes que vous connaissez']")
        nb_modals = await modals.count()

        if nb_modals > 0:
            for i in range(nb_modals):
                candidate = modals.nth(i)
                # Vérifie si le modal est visible
                if await candidate.is_visible():
                    # Vérifie s'il y a au moins un bouton "Se connecter" dedans
                    if await candidate.locator("button:has-text('Se connecter')").count() > 0:
                        modal = candidate
                        break
            if modal:
                break

        await asyncio.sleep(1)  # On attend un peu avant la prochaine tentative

    if modal is None:
        print("⏰ Timeout - Modal des suggestions non trouvé.")
        return 0

    print("✅ Modal pertinent détecté.")
    # On peut afficher les classes CSS du modal pour vérification (facultatif)
    classes = await modal.evaluate("modal => modal.className")
    print("🔍 Classes du modal :", classes)

    # On défile dans le modal pour charger tout son contenu
    await defiler_modal(modal, iterations=30, pause=0.5)

    # Ensuite on envoie les invitations en fonction des mots-clés
    invitations = await envoyer_invitations_dans_modal(modal)
    return invitations

async def naviguer_et_envoyer_invitations(url):
    """
    Fonction principale qui réalise les étapes suivantes :
      1. Lance le navigateur Chrome avec le profil utilisateur.
      2. Va sur l'URL cible sur LinkedIn.
      3. Recherche et clique sur les boutons "Tout afficher" pour ouvrir les modals.
      4. Traite le modal sélectionné et envoie des invitations si les mots-clés sont présents.

    :param url: URL de la page LinkedIn à traiter
    """
    async with async_playwright() as p:
        browser = await p.chromium.launch_persistent_context(
            user_data_dir=CHROME_USER_DATA,
            executable_path=CHROME_PATH,
            headless=False,  # Mode non-headless pour visualiser l'exécution
            args=[
                "--disable-blink-features=AutomationControlled",
                "--no-default-browser-check",
                "--disable-infobars",
                "--disable-gpu",
                "--disable-extensions",
                "--disable-popup-blocking",
                "--remote-debugging-port=9222"
            ]
        )

        page = await browser.new_page()

        # Modification de navigator.webdriver pour réduire la détection d'automatisation
        await page.evaluate("() => { Object.defineProperty(navigator, 'webdriver', { get: () => undefined }) }")

        print(f"🔗 Navigation vers {url}...")
        await page.goto(url, wait_until="load")

        # On repère les boutons "Tout afficher" présents sur la page
        boutons = page.locator("button:has-text('Tout afficher'), a:has-text('Tout afficher')")
        nb_boutons = await boutons.count()
        print(f"🔎 {nb_boutons} sections avec bouton 'Tout afficher' détectées.")

        total_invitations = 0

        # On clique sur chaque bouton "Tout afficher" et on traite le modal qui s'ouvre
        for index in range(nb_boutons):
            bouton = boutons.nth(index)
            await bouton.click()
            await asyncio.sleep(5)  # Attendre que le modal s'ouvre correctement

            # On traite le modal pour envoyer des invitations
            invitations_modal = await traiter_modale(page)
            total_invitations += invitations_modal

        print(f"🎉 Au total, {total_invitations} invitations envoyées avec succès !")
        await browser.close()

if __name__ == "__main__":
    url_cible = "https://www.linkedin.com/mynetwork/grow/"
    asyncio.run(naviguer_et_envoyer_invitations(url_cible))
