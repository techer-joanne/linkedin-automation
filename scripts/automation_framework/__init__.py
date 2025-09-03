"""
Framework d'automatisation modulaire pour navigations web
"""

from .browser_manager import BrowserManager
from .navigation_base import NavigationBase
from .skoda_navigation import SkodaNavigation
from .config import Config

__all__ = ['BrowserManager', 'NavigationBase', 'SkodaNavigation', 'Config'] 