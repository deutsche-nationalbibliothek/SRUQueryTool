from PyQt5.QtWidgets import QMainWindow, QApplication, QPushButton, QWidget, QAction, QTabWidget, QVBoxLayout, QLabel
from app.tab1_sru_dump import sru_dump
from app.tab2_get_fields import get_fields


class SRUDumpWidget(QWidget):
    def __init__(self, parent=None):

        super().__init__(parent)
        self.layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        self.tab1 = sru_dump()
        self.tab2 = get_fields()
        self.tab3 = QWidget()
        self.tabs.addTab(self.tab1, " Metadatendump erstellen ")
        self.tabs.addTab(self.tab2, " Inhalte aus Datei extrahieren (Titeldaten) ")
        #self.tabs.addTab(self.tab3, " Do something else ")
        self.layout.addWidget(self.tabs)
        self.setLayout(self.layout)