import sys
from statistics import median
from wsgiref.util import application_uri

from PyQt6.QtGui import (QIcon, QAction, QShortcut, QKeySequence)
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QListWidget, QPushButton, QHBoxLayout, QLabel,
                             QSlider, QFileDialog, QStackedWidget,
                             QListWidgetItem)

import vlc
from pathlib import Path

import qdarktheme
from qt_material import apply_stylesheet
import qdarkstyle
from qfluentwidgets import PushButton
from qfluentwidgets import PrimaryPushButton
from qfluentwidgets import FluentIcon
import qtawesome as qta

class MenuBar:
    """A class to manage menu bar."""
    def __init__(self, coda_app):
        """Add menu related attributes."""
        self.menu_bar = coda_app.menuBar()
        self.coda_app = coda_app

        media_menu = self.media_menu(coda_app)
        view_menu = self.view_menu()

    def media_menu(self, coda_app):
        """Create Media menu."""
        self.media_menu = self.menu_bar.addMenu("Media")
        self.import_folder_action = QAction("Import Folder")
        self.media_menu.addAction(self.import_folder_action)
        self.import_folder_action.triggered.connect(coda_app.load_folder)
        self.import_folder_action.setShortcut("Ctrl+F")

    def view_menu(self):
        """Create View menu."""
        self.view_menu = self.menu_bar.addMenu("View")
        self.theme_menu = self.view_menu.addMenu("Theme")

        self.dark_theme_action = QAction("Dark Theme")
        self.lightblue_theme_action = QAction("Light Blue")
        self.darkpurple_theme_action = QAction("Dark Purple")
        self.darkblue_theme_action = QAction("Dark Blue")
        self.darkteal_theme_action = QAction("Dark Teal")

        self.theme_menu.addAction(self.dark_theme_action)
        self.theme_menu.addAction(self.lightblue_theme_action)
        self.theme_menu.addAction(self.darkpurple_theme_action)
        self.theme_menu.addAction(self.darkblue_theme_action)
        self.theme_menu.addAction(self.darkteal_theme_action)

        self.dark_theme_action.triggered.connect(self.apply_dark_theme)
        self.lightblue_theme_action.triggered.connect(
            self.apply_lightblue_theme)
        self.darkpurple_theme_action.triggered.connect(
            self.apply_darkpurple_theme)
        self.darkblue_theme_action.triggered.connect(self.apply_darkblue_theme)
        self.darkteal_theme_action.triggered.connect(self.apply_darkteal_theme)

    def apply_dark_theme(self):
        qdarktheme.setup_theme("dark")

    def apply_lightblue_theme(self):
        apply_stylesheet(self.coda_app, theme="light_blue.xml")

    def apply_darkpurple_theme(self):
        apply_stylesheet(self.coda_app, theme="dark_purple.xml")

    def apply_darkblue_theme(self):
        apply_stylesheet(self.coda_app, theme="dark_blue.xml")

    def apply_darkteal_theme(self):
        apply_stylesheet(self.coda_app, theme="dark_teal.xml")
