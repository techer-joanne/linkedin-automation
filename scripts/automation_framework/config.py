"""
Configuration centralisée pour l'automatisation
"""

class Config:
    """Configuration centralisée pour tous les modules"""
    
    # Configuration navigateur
    BROWSER_CONFIG = {
        'headless': False,
        'slow_mo': 1000,
        'args': ['--disable-blink-features=AutomationControlled'],
        'user_agent': "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    
    # Configuration Skoda
    SKODA_CONFIG = {
        'login_url': "https://skoda.erwin-store.com/erwin",
        'vehicle_search_url': "/erwin/showVehicleSearch.do",
        'maintenance_url': "https://skoda.erwin-store.com/erwin/showViewElsaPro.do",
        'credentials': {
            'username': "olivierhummel",
            'password': "DEKRA-a-04122024"
        },
        'default_vin': "TMBJH9NY6TF020271"
    }
    
    # Configuration timeouts
    TIMEOUTS = {
        'short': 1000,
        'medium': 3000,
        'long': 6000
    }
    
    # Sélecteurs communs
    COMMON_SELECTORS = {
        'submit_buttons': [
            'input[type="submit"]',
            'button[type="submit"]',
            'input[value*="Rechercher"]',
            'input[value*="Valider"]',
            'button:has-text("Rechercher")',
            'form input[type="submit"]:first-of-type'
        ],
        'ok_buttons': [
            'input[type="submit"][value="OK"]',
            'input[type="submit"][value="Ok"]',
            'input[type="submit"]',
            'input[value="OK"]',
            'button[type="submit"]',
            'button:has-text("OK")'
        ]
    } 