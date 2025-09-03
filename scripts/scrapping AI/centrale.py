import asyncio
from playwright.async_api import async_playwright

async def main():
    # 1) Lancement de Playwright
    async with async_playwright() as p:
        # 2) Démarrage de Chrome en mode visible (headless=False)
        browser = await p.chromium.launch(
            channel="chrome",
            headless=False
        )

        # 3) Création d'un contexte avec JavaScript activé et un User-Agent récent
        context = await browser.new_context(
            java_script_enabled=True,
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/110.0.5481.178 Safari/537.36"
            ),
            viewport={"width": 1280, "height": 800}
        )

        # 4) Ouvrir une nouvelle page
        page = await context.new_page()

        # --- GESTION DES LOGS (pour le débogage) ---

        # Affiche les messages console (JavaScript) dans la console Python
        page.on("console", lambda msg: print(f"[CONSOLE] {msg.type}: {msg.text}"))

        # Affiche les requêtes échouées (erreurs réseau) dans la console Python
        page.on("requestfailed", lambda req: print(f"[REQUEST FAILED] {req.url} - {req.failure.error_text if req.failure else 'Unknown error'}"))

        # --- FIN GESTION DES LOGS ---

        print("→ Navigation vers https://www.lacentrale.fr/listing")
        try:
            # 5) Accéder à la page (timeout = 60 secondes)
            await page.goto("https://www.lacentrale.fr/listing", timeout=60000)
            print("✅ Page chargée (si JS est bloqué ou adblock actif, vous verrez un message).")
        except Exception as e:
            print(f"⏱ Timeout ou autre erreur lors du chargement : {e}")

        # 6) Laisser la page ouverte 30 secondes pour observer le rendu
        print("⏳ Attente de 30 secondes pour voir si la page se charge correctement...")
        await asyncio.sleep(30)

        # 7) Fermer le navigateur
        await browser.close()
        print("🚪 Navigateur fermé.")

# Exécution du script
if __name__ == "__main__":
    asyncio.run(main())
