from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QFileDialog, QLabel, QSizePolicy, QDialog,
    QProgressBar, QTableWidget, QTableWidgetItem, QMessageBox, QGridLayout, QCheckBox
)
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QMovie, QFont
from app.app_functions import resource_path
#import pandas as pd
from app.workers import Fields_Worker, LoadXMLWorker
from app.expert_mode import ExpertModeWidget
import csv
import openpyxl


# Dummy Field Mapping CSV laden
FIELD_MAPPING_CSV = resource_path("data/field_mapping.csv")
FIELD_MAPPING_DC = resource_path("data/field_mapping_dc.csv")
FIELD_MAPPING_MODS = resource_path("data/field_mapping_mods.csv")
FIELD_MAPPING_RDF = resource_path("data/field_mapping_rdf.csv")

MAPPED_FIELDS = {
    "MARC": [
        "Personenname - Haupteintragung (100 $a)", "GND-ID (100 $0)",
        "Personenname - Nebeneintragung (700 $a)", "GND-ID (700 $0)",
        "Titel (245 $a)", "Erscheinungsdatum (264 $c)",
        "Zusatz zum Titel (245 $b)", "Hochschulschriftenvermerk (alle)",
        "Verfasserangabe (245 $c)", "Ausgabebezeichnung (250 $a)",
        "Publikationsort (264 $a)",  "Links (856 $u)",
        "Verlag (264 $b)", "DDC-Notation (082 $a)",
    ],
    "DC": [
        "Urheber (dc:creator)", "Typ (dc:type)",
        "Titel (dc:title)", "Format (dc:format)",
        "Thema (dc:subject)", "URL (dc:identifier tel:URL)",
        "Verlag (dc:publisher)", "URN (dc:identifier tel:URN)",
        "Zeitangabe (dc:date)", "DOI (dc:identifier tel:DOI)",
        "Sprache (dc:language)", "ISBN (dc:identifier tel:ISBN)",
        "Beschreibung (dc:description)", "ISSN (dc:identifier tel:ISSN)",
        "Beziehung (dc:relation)", "ZDBID (dc:identifier dnb:ZDBID)",
        "Rechte (dc:rights)", "Alle Identifier (dc:identifier)"
    ],
"MODS": [
        "Titel (titleInfo/title)", "Sprache des Werks (language/languageTerm)",
        "Untertitel (titleInfo/subTitle)", "Inhaltsangabe/Abstract (abstract)",
        "Urheber (name/'aut')", "Überg. Werk (Serie) (relatedItem/series/title)",
        "Mitwirkender (name/not'aut')", "Geogr. Schlagwort (subject/geographic)",
        "Körperschaft (name/corporate)", "Seitenangabe (physicalDescription/extent)",
        "Erscheinungsort (originInfo/place)", "Format (physicalDescription/form)",
        "Verlag (originInfo/publisher)", "DNB-Signatur (classification (DNB))",
        "Erscheinungsjahr (originInfo/dateIssued)", "Erscheinungsform (issuance)",
        "Verlagsort (Code) (originInfo/place)", "Schlagwort (GND) (subject/topic)",
        "Ressourcentyp (typeOfResource)", "DDC-Sachgruppe (classification (DDC))",
        ],
    "RDF": [
        "Titel", "ISBN",
        "Untertitel", "OCLC-Nummer",
        "Verfasser", "URN",
        "Urheber", "DDC-Sachgruppe",
        "Erscheinungsjahr", "Sprache",
        "Verlag", "Medientyp",
        "Erscheinungsort", "Inhaltstyp",
        "Verlagsort und Verlag", "Datenträger",
        "Lizenzhinweis", "Datenträgerformat"
    ]
}

def load_mapping(filepath, key_col, val_col):
  with open(filepath, mode="r", encoding="utf-8", newline="") as f:
    return {row[key_col]: row[val_col] for row in csv.DictReader(f)}

class get_fields(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        #self.df_mapping = pd.read_csv(FIELD_MAPPING_CSV, encoding="utf-8")
        #self.df_mapping_dc = pd.read_csv(FIELD_MAPPING_DC, encoding="utf-8")
        #self.df_mapping_mods = pd.read_csv(FIELD_MAPPING_MODS, encoding="utf-8")
        #self.df_mapping_rdf = pd.read_csv(FIELD_MAPPING_RDF, encoding="utf-8")
        self.mapping = load_mapping(FIELD_MAPPING_CSV, "heading", "marc_field")
        self.mapping_dc = load_mapping(FIELD_MAPPING_DC, "name", "dc_field")
        self.mapping_mods = load_mapping(FIELD_MAPPING_MODS, "name", "mods_field")
        self.mapping_rdf = load_mapping(FIELD_MAPPING_RDF, "name", "rdf_field")


        self.records = None
        self.additional_fields = []
        self.layout = QVBoxLayout(self)
        self.layout.setSpacing(10)
        self.layout.setContentsMargins(20, 20, 20, 20)

        self.intro_label = QLabel("""Prototyp für die Verarbeitung von Metadaten-XML-Dateien. Bislang ausschließlich für DNB-Titeldaten geeignet.""")
        self.intro_label.setWordWrap(True)  # wrap text
        self.intro_label.setOpenExternalLinks(True)  # allows the links to be clickable
        #self.intro_label.setAlignment(Qt.AlignCenter)
        self.layout.addWidget(self.intro_label)

        # Dateiupload
        self.btn_load = QPushButton("Metadaten-XML laden")
        self.btn_load.setFixedSize(220, 40)
        self.layout.addWidget(self.btn_load, alignment=Qt.AlignHCenter)

        self.success_label = QLabel(f"Erfolg!")
        self.layout.addWidget(self.success_label)
        self.success_label.setVisible(False)
        self.layout.addWidget(self.success_label, alignment=Qt.AlignHCenter)

        # Abstandshalter
        self.layout.addSpacing(20)

        # Spinner-Animation
        self.spinner_label = QLabel(self)
        self.spinner_label.setAlignment(Qt.AlignCenter)
        self.spinner = QMovie(resource_path("images/spinner.gif"))
        self.spinner.setScaledSize(QSize(40, 40))  # optional: Spinnergröße anpassen
        self.spinner_label.setMovie(self.spinner)
        self.spinner_label.setVisible(False)
        self.layout.addWidget(self.spinner_label)



# -------  FELDAUSWAHL ---------------
        # Bereich ist zu beginn nicht sichtbar:
        self.fields_area = QWidget()
        fields_layout = QVBoxLayout(self.fields_area)
        fields_layout.setContentsMargins(0, 0, 0, 0)
        fields_layout.setSpacing(10)


        text1 = QLabel("Bitte wählen Sie die gewünschten Felder aus:")
        font = QFont()
        font.setBold(True) # text fett machen
        text1.setFont(font)
        fields_layout.addWidget(text1)

        self.grid = QGridLayout()
        fields_layout.addLayout(self.grid)

        self.list_fields = []
        #for i, feld in enumerate(feld_namen):
        #    item = QCheckBox(feld)
        #    item.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        #    item.setMinimumHeight(18)
        #    item.setMaximumHeight(18)
        #    grid.addWidget(item, i // 2, i % 2)  # 2 Spalten
        #    self.list_fields.append(item)
        #    item.stateChanged.connect(self.update_label)

        #fields_layout.addLayout(grid)

        # Label to display currently selected fields
        self.label_fields = QLabel("Ausgewählte Felder: ")
        #layout.addWidget(self.label_fields)

        #self.setLayout(self.layout)

# --------------- ENDE FELDAUSWAHL ------------------------------------

#---------------- VERBINDUNG EXPERTENMODUS ----------------------------

        self.expert_mode = ExpertModeWidget()
        fields_layout.addWidget(self.expert_mode)

# ---------------------- Expertenmodus ENDE----------------------


        # Abstandshalter
        fields_layout.addSpacing(10)

        # Test: Start Button und Progress-Bar nebeneinander:
        do_this_layout = QHBoxLayout()

        # Start-Button
        self.btn_start = QPushButton("Let's go!")
        self.btn_start.setDisabled(True)
        do_this_layout.addWidget(self.btn_start)

        # Fortschrittsanzeige
        self.progress = QProgressBar()
        self.progress.setValue(0)
        do_this_layout.addWidget(self.progress)

        fields_layout.addLayout(do_this_layout)

        # Download Buttons
        dl_layout = QHBoxLayout()
        #---
        self.btn_preview = QPushButton("Vorschau anzeigen")
        self.btn_preview.setFixedSize(220, 40)
        #---
        self.btn_download_csv = QPushButton("Download CSV")
        self.btn_download_csv.setFixedSize(220, 40)
        #---
        self.btn_download_xlsx = QPushButton("Download Excel")
        self.btn_download_xlsx.setFixedSize(220, 40)
        self.btn_preview.setDisabled(True)
        self.btn_download_csv.setDisabled(True)
        self.btn_download_xlsx.setDisabled(True)
        dl_layout.addWidget(self.btn_preview)
        dl_layout.addWidget(self.btn_download_csv)
        dl_layout.addWidget(self.btn_download_xlsx)
        fields_layout.addLayout(dl_layout)

        # Events
        self.btn_load.clicked.connect(self.load_file)
        self.btn_start.clicked.connect(self.start_processing)
        self.btn_preview.clicked.connect(self.show_table_preview)
        self.btn_download_csv.clicked.connect(self.download_csv)
        self.btn_download_xlsx.clicked.connect(self.download_excel)

        # Kompletter Bereich zunächst unsichtbar
        self.fields_area.setVisible(False)

        # Container erst jetzt dem Hauptlayout hinzufügen
        self.layout.addWidget(self.fields_area)

        # Freien Platz immer unterhalb des Inhalts halten
        self.layout.addStretch()

    def update_label(self):
        # Collect all checked checkboxes
        checked = [item.text() for item in self.list_fields if item.isChecked()]
        self.label_fields.setText(f"Ausgewählte Felder: {', '.join(checked)}")

    def load_file(self):
        filename, _ = QFileDialog.getOpenFileName(self, "XML-Datei öffnen", "", "XML-Dateien (*.xml)")
        if not filename:
            return

        # Alten Zustand zurücksetzen
        self.fields_area.setVisible(False)
        self.success_label.setVisible(False)

        self.records = None
        self.format = None

        # Alte Ergebnisse zurücksetzen
        if hasattr(self, "df_result"):
            self.result_data = None

        self.btn_start.setDisabled(True)
        self.btn_preview.setDisabled(True)
        self.btn_download_csv.setDisabled(True)
        self.btn_download_xlsx.setDisabled(True)
        self.progress.setValue(0)

        # Spinner starten
        self.spinner_label.setVisible(True)
        self.spinner.start()

        # Worker starten
        self.loader = LoadXMLWorker(filename)
        self.loader.finished.connect(self.on_file_loaded)
        self.loader.start()

    def on_file_loaded(self, records, file_format, error_message):
        self.spinner.stop()
        self.spinner_label.setVisible(False)

        if error_message:
            QMessageBox.critical(self, "Fehler", f"XML konnte nicht geladen werden:\n{error_message}")
            return

        self.records = records
        self.format = file_format
        self.setup_fields_for_format(file_format)
        self.success_label.setText(f"{len(records)} Datensätze eingelesen; {file_format} erkannt.")
        self.success_label.setVisible(True)
        self.fields_area.setVisible(True)
        self.btn_start.setDisabled(False)

    def setup_fields_for_format(self, file_format):
        # 1. Altes Grid leeren und bestehende Widgets löschen
        while self.grid.count():
            item = self.grid.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

        self.list_fields.clear()

        # 2. Passende Felder holen (Fallback auf MARC, falls Format unbekannt)
        feld_namen = MAPPED_FIELDS.get(file_format, MAPPED_FIELDS["MARC"])

        # 3. Neue Checkboxen generieren und ins Grid setzen
        for i, feld in enumerate(feld_namen):
            item = QCheckBox(feld)
            item.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
            item.setMinimumHeight(18)
            item.setMaximumHeight(18)
            self.grid.addWidget(item, i // 2, i % 2)  # 2 Spalten
            self.list_fields.append(item)
            item.stateChanged.connect(self.update_label)

        if file_format == "DC":
            self.expert_mode.setVisible(False)
        elif file_format == "MARC":
            self.expert_mode.setVisible(True)
        elif file_format == "MODS":
            self.expert_mode.setVisible(False)
        else:
            self.expert_mode.setVisible(False)


    def start_processing(self):
        entities = [item.text() for item in self.list_fields if item.isChecked()]
        if not self.records:
            QMessageBox.warning(self, "Fehler", "Bitte zuerst eine XML-Datei laden.")
            return

        expert_fields = self.expert_mode.get_fields()
        combined_fields = entities + expert_fields #self.additional_fields
        fields = self.extract_values(
            combined_fields,
            self.format
        )

        # Spinner starten
        self.spinner_label.setVisible(True)
        self.spinner.start()

        # Worker starten
        self.worker = Fields_Worker(self.records, fields, self.format) #marc21)
        self.worker.progress.connect(self.progress.setValue)
        self.worker.finished.connect(self.on_fields_processed)
        self.worker.start()

        self.btn_start.setDisabled(True)

    def on_fields_processed(self, result_list):
        self.spinner.stop()
        self.spinner_label.setVisible(False)
        self.btn_start.setDisabled(False)
        self.btn_preview.setDisabled(False)
        self.btn_download_csv.setDisabled(False)
        self.btn_download_xlsx.setDisabled(False)
        self.progress.setValue(100)

        self.result_data = result_list



    def extract_values(self, fields, file_format):
        # Feld Mapping in dict
        if file_format == "MARC":
            result = {"idn": "marc:controlfield[@tag='001']"}
            for field in fields:
                if ',' in field:
                    # Additional field in expert mode
                    name, datafield, subfield = field.split(',')
                    result[name] = f"marc:datafield[@tag='{datafield.strip()}']/marc:subfield[@code='{subfield.strip()}']"
                else:
                    #match = self.df_mapping[self.df_mapping['heading'] == field]
                    #if not match.empty:
                    #    result[field] = match['marc_field'].values[0]
                    if field in self.mapping:
                        result[field] = self.mapping[field]
            return result
        elif file_format == "DC":
            result = {"idn": ".//dc:identifier[@xsi:type='dnb:IDN']/text()"}
            for field in fields:
                field_name = field.split(" (")[0]
                if field_name in self.mapping_dc:
                    result[field] = self.mapping_dc[field_name]
            return result
        elif file_format == "MODS":
            result = {"idn": ".//mods:recordInfo/mods:recordIdentifier[@source='dnb']/text()"}
            for field in fields:
                for name, mods_xpath in self.mapping_mods.items():
                    if field.startswith(name):
                        result[field] = mods_xpath
                        break
            return result
        elif file_format == "RDF":
            result = {"idn": ".//dc:identifier[starts-with(text(), '(DE-101)')]/text()"}
            for field in fields:
                for name, rdf_xpath in self.mapping_rdf.items():
                    if field.startswith(name):
                        result[field] = rdf_xpath
                        break
            return result

    def show_table_preview(self):
        if not hasattr(self, "result_data") or not self.result_data:
            QMessageBox.warning(self, "Keine Daten", "Es gibt noch keine Ergebnisse zum Anzeigen.")
            return

        dialog = QDialog(self)
        dialog.setWindowTitle("Tabellen-Vorschau")
        dialog.resize(800, 600)
        layout = QVBoxLayout(dialog)

        table = QTableWidget()

        headers = list(self.result_data[0].keys())
        headers.remove("idn")
        headers.insert(0, "idn")

        table.setColumnCount(len(headers))
        table.setRowCount(len(self.result_data))
        table.setHorizontalHeaderLabels(headers)

        for i, row_dict in enumerate(self.result_data):
            for j, header in enumerate(headers):
                value = row_dict.get(header)
                table.setItem(i, j, QTableWidgetItem(str(value) if value is not None else ""))

        layout.addWidget(table)
        dialog.exec_()

    def download_csv(self):
        if hasattr(self, 'result_data') and self.result_data:
            path, _ = QFileDialog.getSaveFileName(self, "CSV speichern", "", "CSV Dateien (*.csv)")
            if path:
                headers = list(self.result_data[0].keys())
                headers.remove("idn")
                headers.insert(0, "idn")
                with open(path, mode="w", encoding="utf-8", newline="") as f:
                    writer = csv.DictWriter(f, fieldnames=headers)
                    writer.writeheader()
                    writer.writerows(self.result_data)
                QMessageBox.information(self, "Gespeichert", "CSV Datei erfolgreich gespeichert.")

    def download_excel(self):
        if hasattr(self, 'result_data') and self.result_data:
            path, _ = QFileDialog.getSaveFileName(self, "Excel speichern", "", "Excel Dateien (*.xlsx)")
            if path:
                wb = openpyxl.Workbook()
                ws = wb.active
                headers = list(self.result_data[0].keys())
                headers.remove("idn")
                headers.insert(0, "idn")
                ws.append(headers)

                for row_dict in self.result_data:
                    ws.append([row_dict.get(col) for col in headers])

                wb.save(path)
                QMessageBox.information(self, "Gespeichert", "Excel Datei erfolgreich gespeichert.")
