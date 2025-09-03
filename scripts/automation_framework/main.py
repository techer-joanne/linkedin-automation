"""
Point d'entrée principal pour l'automatisation modulaire
"""

import asyncio
from .browser_manager import BrowserManager
from .skoda_navigation import SkodaNavigation

async def run_skoda_automation():
    """Exécuter l'automatisation Skoda"""
    
    async with BrowserManager() as browser_manager:
        # Initialiser la navigation Skoda
        skoda_nav = SkodaNavigation(browser_manager)
        
        # Exécuter le flux complet
        result = await skoda_nav.execute_full_flow()
        
        print(f"\n🎯 RÉSULTAT FINAL: {result}")
        return result

def main():
    """Fonction principale"""
    
    try:
        result = asyncio.run(run_skoda_automation())
        
    except KeyboardInterrupt:
        print("\n⚠️ Interruption utilisateur")
    except Exception as e:
        print(f"❌ Erreur: {e}")

if __name__ == "__main__":
    main() 