from PyQt5.QtWidgets import (QFrame, QVBoxLayout, QHBoxLayout, QLabel, QTextEdit, QPushButton, QMessageBox)
from PyQt5.QtCore import Qt, pyqtSignal

class ExpertModeWidget(QFrame):
    fields_changed = pyqtSignal(list)

    def __init__(self, parent=None):
        super().__init__(parent)

        self.additional_fields = []

        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)

        # Header
        self.expert_label = QLabel(
            "<b>Expertenmodus</b> (klicken zum Aktivieren)"
        )
        self.expert_label.setAlignment(Qt.AlignCenter)
        self.expert_label.setFixedHeight(30)
        self.expert_label.setStyleSheet(
            "background-color: #B6C73F; padding: 3px;"
        )
        layout.addWidget(self.expert_label)

        # Eingabe + Button
        input_layout = QHBoxLayout()

        self.info_label = QLabel(
            "Feld nach folgendem Muster eingeben: "
            "Name (frei wählbar), Datafield, Subfield"
        )
        self.info_label.setWordWrap(True)
        self.info_label.hide()
        input_layout.addWidget(self.info_label)

        self.text_expert = QTextEdit()
        self.text_expert.setPlaceholderText("test, 489, b")
        self.text_expert.setFixedHeight(50)
        self.text_expert.setStyleSheet("background-color: white")
        self.text_expert.hide()
        input_layout.addWidget(self.text_expert, stretch=2)

        self.btn_add = QPushButton("Übernehmen")
        self.btn_add.setFixedSize(150, 40)
        self.btn_add.setStyleSheet(
            "background-color: #B6C73F; color: black"
        )
        self.btn_add.hide()
        input_layout.addWidget(self.btn_add, stretch=1)

        layout.addLayout(input_layout)

        # Zusatzfelder
        list_layout = QHBoxLayout()

        self.label_additional = QLabel("Zusatzfelder: []")
        self.label_additional.setWordWrap(True)
        self.label_additional.setAlignment(
            Qt.AlignTop | Qt.AlignLeft
        )
        self.label_additional.hide()
        list_layout.addWidget(self.label_additional, stretch=2)

        button_layout = QVBoxLayout()

        self.btn_remove_last = QPushButton("Letztes entfernen")
        self.btn_remove_last.setFixedSize(150, 40)
        self.btn_remove_last.setStyleSheet(
            "background-color: #B6C73F; color: black"
        )
        self.btn_remove_last.hide()

        self.btn_clear = QPushButton("Liste leeren")
        self.btn_clear.setFixedSize(150, 40)
        self.btn_clear.setStyleSheet(
            "background-color: #B6C73F; color: black"
        )
        self.btn_clear.hide()

        button_layout.addWidget(self.btn_remove_last)
        button_layout.addWidget(self.btn_clear)

        list_layout.addLayout(button_layout)
        layout.addLayout(list_layout)

        # Events
        self.expert_label.mousePressEvent = self.toggle_expert_mode
        self.btn_add.clicked.connect(self.add_field)
        self.btn_remove_last.clicked.connect(self.remove_last_field)
        self.btn_clear.clicked.connect(self.clear_fields)

    def toggle_expert_mode(self, event):
        visible = not self.text_expert.isVisible()

        widgets = [
            self.info_label,
            self.text_expert,
            self.btn_add,
            self.label_additional,
            self.btn_remove_last,
            self.btn_clear
        ]

        for widget in widgets:
            widget.setVisible(visible)

    def add_field(self):
        text = self.text_expert.toPlainText().strip("\"' ")

        if not text:
            QMessageBox.warning(
                self,
                "Fehler",
                "Bitte zuerst ein Feld eingeben."
            )
            return

        self.additional_fields.append(text)

        self.update_additional_label()
        self.text_expert.clear()

        self.fields_changed.emit(self.additional_fields.copy())

    def remove_last_field(self):
        if not self.additional_fields:
            QMessageBox.warning(
                self,
                "Fehler",
                "Keine Felder zum Entfernen."
            )
            return

        removed = self.additional_fields.pop()

        self.update_additional_label()

        QMessageBox.information(
            self,
            "Entfernt",
            f"Feld '{removed}' entfernt."
        )

        self.fields_changed.emit(self.additional_fields.copy())

    def clear_fields(self):
        self.additional_fields.clear()
        self.update_additional_label()

        self.fields_changed.emit(self.additional_fields.copy())

    def update_additional_label(self):
        self.label_additional.setText(
            f"Zusatzfelder: {self.additional_fields}"
        )

    def get_fields(self):
        """Gibt die aktuell eingetragenen Zusatzfelder zurück."""
        return self.additional_fields.copy()