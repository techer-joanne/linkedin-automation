# Framework d'Automatisation Modulaire

## Structure du Projet

```
automation_framework/
├── __init__.py              # Package principal
├── config.py                # Configuration centralisée
├── browser_manager.py       # Gestionnaire de navigateur
├── navigation_base.py       # Classe de base pour navigations
├── skoda_navigation.py      # Navigation Skoda spécifique
├── example_new_navigation.py # Exemple de nouvelle navigation
├── main.py                  # Point d'entrée principal
└── README.md               # Documentation
```

## Avantages de l'Architecture Modulaire

### 1. **Réutilisabilité**
- Code de base réutilisable pour toutes les navigations
- Gestionnaire de navigateur centralisé
- Méthodes utilitaires communes

### 2. **Extensibilité**
- Ajout facile de nouvelles navigations
- Configuration centralisée
- Pas besoin de réécrire le code de base

### 3. **Maintenabilité**
- Séparation des responsabilités
- Code organisé et structuré
- Modifications localisées

## Comment Ajouter une Nouvelle Navigation

### Étape 1 : Créer une nouvelle classe

```python
# scripts/automation_framework/ma_nouvelle_navigation.py
from .navigation_base import NavigationBase

class MaNouvelleNavigation(NavigationBase):
    """Navigation pour mon nouveau site"""
    
    def __init__(self, browser_manager, config=None):
        super().__init__(browser_manager, config)
        
        # Configuration spécifique
        self.custom_config = {
            'site_url': "https://monsite.com",
            'credentials': {
                'username': "utilisateur",
                'password': "motdepasse"
            }
        }
    
    async def login(self):
        """Implémentation de la connexion"""
        print("🔑 CONNEXION MON SITE")
        
        # Aller à la page de connexion
        await self.page.goto(self.custom_config['site_url'])
        
        # Remplir les identifiants
        await self.fill_field(
            ['input[name="username"]'],
            self.custom_config['credentials']['username'],
            "Nom d'utilisateur"
        )
        
        await self.fill_field(
            ['input[name="password"]'],
            self.custom_config['credentials']['password'],
            "Mot de passe"
        )
        
        # Cliquer sur connexion
        return await self.click_button(
            ['button[type="submit"]'],
            "Connexion"
        )
    
    async def navigate_to_target(self):
        """Navigation vers l'objectif"""
        print("🎯 NAVIGATION VERS PAGE CIBLE")
        
        # Logique de navigation spécifique
        await self.page.goto(f"{self.custom_config['site_url']}/dashboard")
        
        # Vérifications et actions spécifiques
        return True
```

### Étape 2 : Créer un script d'utilisation

```python
# scripts/mon_script.py
import asyncio
from automation_framework.browser_manager import BrowserManager
from automation_framework.ma_nouvelle_navigation import MaNouvelleNavigation

async def main():
    async with BrowserManager() as browser_manager:
        # Initialiser la navigation
        nav = MaNouvelleNavigation(browser_manager)
        
        # Exécuter le flux
        result = await nav.execute_full_flow()
        
        print(f"Résultat: {result}")

if __name__ == "__main__":
    asyncio.run(main())
```

### Étape 3 : Ajouter au package (optionnel)

```python
# scripts/automation_framework/__init__.py
from .ma_nouvelle_navigation import MaNouvelleNavigation

__all__ = ['BrowserManager', 'NavigationBase', 'SkodaNavigation', 'MaNouvelleNavigation']
```

## Configuration

### Configuration Centralisée

Toutes les configurations sont centralisées dans `config.py` :

```python
# Ajouter une nouvelle configuration
NOUVEAU_SITE_CONFIG = {
    'url': "https://nouveausite.com",
    'credentials': {
        'username': "user",
        'password': "pass"
    }
}
```

### Configuration du Navigateur

```python
BROWSER_CONFIG = {
    'headless': False,          # Mode visible
    'slow_mo': 1000,           # Ralentissement
    'args': [...],             # Arguments Chrome
    'user_agent': "..."        # User Agent
}
```

## Méthodes Utilitaires Disponibles

### NavigationBase fournit :

- `fill_field()` : Remplir un champ avec plusieurs sélecteurs
- `click_button()` : Cliquer sur un bouton avec plusieurs sélecteurs
- `wait_for_url_change()` : Attendre un changement d'URL
- `handle_disclaimer()` : Gérer les disclaimers standards

### BrowserManager fournit :

- `new_page()` : Créer une nouvelle page
- `get_all_pages()` : Récupérer toutes les pages
- `wait_for_popup()` : Attendre l'ouverture d'une popup
- `find_page_by_url_pattern()` : Trouver une page par URL

## Utilisation

### Exécuter Skoda (existant)

```bash
cd scripts
python skoda_modular.py
```

### Exécuter depuis le framework

```bash
cd scripts/automation_framework
python main.py
```

### Tester une nouvelle navigation

```bash
cd scripts/automation_framework
python example_new_navigation.py
```

## Exemple Complet

Voir `example_new_navigation.py` pour un exemple complet d'implémentation d'une nouvelle navigation.

## Bonnes Pratiques

1. **Hériter de NavigationBase** : Utiliser toujours la classe de base
2. **Configuration centralisée** : Ajouter les configurations dans `config.py`
3. **Méthodes utilitaires** : Utiliser les méthodes fournies par la classe de base
4. **Gestion d'erreurs** : Implémenter une gestion d'erreurs robuste
5. **Logging** : Utiliser des messages informatifs pour le suivi

Cette architecture permet d'ajouter facilement de nouvelles navigations sans réécrire le code de base. 