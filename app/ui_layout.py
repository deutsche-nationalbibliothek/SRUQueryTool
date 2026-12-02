from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QGridLayout, QSpacerItem, QSizePolicy
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap
from app.styles import MAIN_STYLE, EXIT_BUTTON_STYLE
from app.app_functions import resource_path
from app.ui_tabs import SRUDumpWidget

class DNBLapp(QMainWindow):
    def __init__(self):
        super().__init__()
        app = QApplication.instance()
        font = app.font()
        font.setFamily("Verdana")
        font.setPointSize(10)
        app.setFont(font)
        self.setWindowTitle("DNBLapp")
        self.setFixedSize(750, 900)
        self.setStyleSheet(MAIN_STYLE)

        # Zentrales Widget und Layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        self.layout = QVBoxLayout(central_widget)  # Als Instanzvariable speichern

        # Logo + Titel
        title_layout = QGridLayout()

        # Titel mittig
        self.title_label = QLabel("DNB SRU Query Tool")
        self.title_label.setStyleSheet("font-size: 24px; font-weight: bold;")
        self.title_label.setAlignment(Qt.AlignCenter)
        title_layout.addWidget(self.title_label, 0, 1, alignment=Qt.AlignCenter)

        # Logo rechts
        self.logo_label = QLabel()
        pixmap = QPixmap(resource_path("images/logo.gif"))
        self.logo_label.setPixmap(pixmap.scaled(90, 80, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        title_layout.addWidget(self.logo_label, 0, 2, alignment=Qt.AlignRight)

        # Leere linke Spalte
        title_layout.setColumnStretch(0, 1)
        title_layout.setColumnStretch(1, 0)  # Mitte fix
        title_layout.setColumnStretch(2, 1)

        # Ins Hauptlayout einfügen
        self.layout.insertLayout(0, title_layout)

        # Rest des Inhalts in einem Layout (wieder hinzufügen!)
        content_layout = QVBoxLayout()
        #content_layout.addStretch() #Falls mehr Abstand zwischen Gesamttitel und Tabs gewünscht ist, hier Kommentar entfernen

        # Tabs einbinden
        self.tab_widget = SRUDumpWidget(self)
        content_layout.addWidget(self.tab_widget)  # content_layout verwenden

        # Exit-Button
        exit_layout = QHBoxLayout()
        exit_layout.addStretch()
        self.exit_button = QPushButton("Schließen")
        self.exit_button.setStyleSheet(EXIT_BUTTON_STYLE)
        self.exit_button.setFixedSize(180, 40)
        self.exit_button.clicked.connect(self.close)
        exit_layout.addWidget(self.exit_button)
        content_layout.addLayout(exit_layout)

        self.layout.addLayout(content_layout)

        self.show()
