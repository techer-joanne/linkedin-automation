# 🚀 LinkedIn Automation - Invitation Sender

Automatisation intelligente d'envoi d'invitations LinkedIn ciblées avec Playwright et Python.

## 📋 Description

Ce projet automatise l'envoi d'invitations LinkedIn en ciblant des profils spécifiques basés sur des mots-clés métier. Il utilise Playwright pour interagir avec l'interface LinkedIn de manière optimisée et rapide.

## ✨ Fonctionnalités

- ✅ **Ciblage intelligent** : Analyse des profils avec mots-clés métier
- ✅ **Interface modal** : Gestion complète de la modal "Tout afficher" de LinkedIn  
- ✅ **Scroll automatique** : Chargement progressif de tous les profils disponibles
- ✅ **Mode ultra-rapide** : Optimisé pour vitesse maximale avec délais minimums
- ✅ **Debug avancé** : Logs détaillés et captures d'écran pour diagnostic
- ✅ **Gestion d'erreurs** : Robuste face aux changements d'interface LinkedIn

## 🎯 Scripts Disponibles

| Script | Description | Usage |
|--------|-------------|--------|
| `AJOUE_LINKDIN_FAST.py` | **Version ultra-rapide** ⚡ | Production quotidienne |
| `AJOUE_LINKDIN_MODAL_DEBUG.py` | Version debug complète 🔍 | Tests et diagnostics |
| `AJOUE_LINKDIN_MODAL.py` | Version équilibrée 🎯 | Usage standard |
| `AJOUE_LINKDIN_OK.py` | Version originale 📜 | Référence historique |

## 🚀 Installation

1. **Cloner le repository**
```bash
git clone https://github.com/votre-username/linkedin-automation.git
cd linkedin-automation
```

2. **Installer les dépendances**
```bash
pip install playwright asyncio
playwright install chromium
```

3. **Configuration Chrome**
   - Connectez-vous à LinkedIn dans Chrome
   - Vérifiez le chemin `USER_DATA` dans les scripts

## ⚡ Utilisation Rapide

**Mode ultra-rapide (recommandé) :**
```bash
python scripts/link_jo/AJOUE_LINKDIN_FAST.py
```

**Mode debug (pour tests) :**
```bash
python scripts/link_jo/AJOUE_LINKDIN_MODAL_DEBUG.py
```

## 🎯 Mots-clés Ciblés

Les profils sont analysés pour ces mots-clés :

**Tech & Data :**
- `data`, `Data Science`, `Data engineer`
- `machine learning`, `ML`, `Deep Learning`
- `computer vision`, `AI engineer`

**Postes de Direction :**
- `IT Manager`, `IT Director`
- `Lead Data Scientist`
- `Responsable IT`

**Développement :**
- `développeur`, `ingénieur`
- `Developer`, `Engineer`

## 📊 Performance

| Version | Délai/clic | Profils/min | Usage |
|---------|------------|-------------|-------|
| **FAST** | 0.5s | ~80-100 | ⚡ Production |
| **DEBUG** | 1.5s | ~40-50 | 🔍 Tests |
| **MODAL** | 1.0s | ~60-70 | 🎯 Standard |

## 🔧 Configuration

### Fichier `.claude/settings.json`
```json
{
  "settings": {
    "delays": {
      "scroll_wait": 0.8,
      "click_wait": 0.5,
      "confirmation_wait": 0.3
    },
    "limits": {
      "max_profiles_per_session": 300,
      "batch_size": 10
    }
  }
}
```

## 📸 Captures d'écran

Le script génère automatiquement des captures pour diagnostic :
- `debug_final.png` - État final en mode debug
- `linkedin_fast_final.png` - État final en mode rapide
- `linkedin_modal_final.png` - État final en mode modal

## ⚠️ Sécurité et Conformité

- ✅ **Respecte les termes de LinkedIn** : Délais entre actions
- ✅ **Pas de données sensibles** : Utilise votre session Chrome existante
- ✅ **Ciblage éthique** : Uniquement sur profils pertinents
- ✅ **Limites de taux** : Évite le spam et les blocages

## 🛠️ Développement

### Structure du projet
```
linkedin-automation/
├── scripts/link_jo/          # Scripts principaux
├── .claude/                  # Configuration Claude
├── .git/                     # Repository Git
├── .gitignore               # Fichiers à ignorer
└── README.md                # Ce fichier
```

### Ajouter de nouveaux mots-clés
Modifiez la liste `MOTS_CLES` dans le script choisi :
```python
MOTS_CLES = [
    "votre_nouveau_mot_cle",
    # ... autres mots-clés
]
```

## 🐛 Dépannage

**Problème : "Modal non détectée"**
- Vérifiez que vous êtes connecté à LinkedIn
- Essayez un scroll manuel avant de relancer

**Problème : "Boutons non visibles"**  
- Utilisez la version DEBUG pour diagnostiquer
- Vérifiez les captures d'écran générées

**Problème : Trop lent**
- Utilisez `AJOUE_LINKDIN_FAST.py`
- Réduisez les délais dans le code si nécessaire

## 📈 Optimisations Appliquées

1. **Extraction de texte améliorée** - Récupère titre + bio des profils
2. **Traitement par batch** - Traite 10 profils simultanément  
3. **Délais optimisés** - Réduits de 70% par rapport à la v1
4. **Scroll intelligent** - Détecte automatiquement la fin du chargement
5. **Gestion d'erreurs robuste** - Continue même en cas d'erreurs mineures

## 📝 Changelog

### v1.0.0 (Actuel)
- ✅ Version ultra-rapide avec optimisations majeures
- ✅ Support complet de la modal LinkedIn
- ✅ Extraction de texte robuste
- ✅ Configuration Claude complète
- ✅ Documentation complète

## 🤝 Contribution

Contributions bienvenues ! Ouvrez une issue ou créez une pull request.

## 📄 Licence

Ce projet est à des fins éducatives et d'automatisation personnelle. Respectez les termes de service de LinkedIn.

---

**⚡ Version ultra-rapide recommandée pour usage quotidien !** 