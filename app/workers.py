from PyQt5.QtCore import QThread, pyqtSignal
#import pandas as pd
import csv
from lxml import etree
import unicodedata
from copy import deepcopy
from app.sru_functions import dnb_sru, dnb_sru_number
from app.app_functions import resource_path

## Worker:
class DNBNumberWorker(QThread):
    finished = pyqtSignal(object)

    def __init__(self, query, metadata, base_url):
        super().__init__()
        self.query = query
        self.metadata = metadata
        self.base_url = base_url

    def run(self):
        try:
            result = dnb_sru_number(self.query, self.metadata, self.base_url)
            self.finished.emit(result)
        except Exception as e:
            self.finished.emit(f"FEHLER: {str(e)}")


class DNBSRUThread(QThread):
    progress_signal = pyqtSignal(int)
    result_signal = pyqtSignal(bool)

    def __init__(self, query, metadata, base_url, filename):
        super().__init__()
        self.query = query
        self.metadata = metadata
        self.base_url = base_url
        self.filename = filename
        self._is_running = True

    def run(self):
        # Übergabe `is_running` Funktion an `dnb_sru`
        success = dnb_sru(self.query, self.metadata, self.base_url, self.progress_signal, self.filename,
                          self.is_running)
        if self.is_running():
            self.result_signal.emit(success)
        else:
            self.progress_signal.emit(0)

    def stop(self):
        self._is_running = False

    def is_running(self):
        return self._is_running

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.logo_label.setGeometry(self.width() - 60, 10, 50, 50)


class Fields_Worker(QThread):
    progress = pyqtSignal(int)
    finished = pyqtSignal(list)

    def __init__(self, records, fields, file_format):
        super().__init__()
        self.records = records
        self.fields = fields
        self.file_format = file_format

    def run(self):
        result = []
        total = len(self.records)
        heading_to_name = {}

        if self.file_format == "MARC":
            namespaces = {"marc": "http://www.loc.gov/MARC21/slim"}
            FIELD_MAPPING_CSV = resource_path("data/field_mapping.csv")
            with open(FIELD_MAPPING_CSV, mode="r", encoding="utf-8", newline="") as f:
                heading_to_name = {row["heading"]: row["name"] for row in csv.DictReader(f)}
        elif self.file_format == "DC":
            namespaces = {"dc": "http://purl.org/dc/elements/1.1/",
                          "xsi": "http://www.w3.org/2001/XMLSchema-instance",
                          "dnb": "http://d-nb.de/standards/dnbterms",
                          "tel": "http://krait.kb.nl/coop/tel/handbook/telterms.html"}
        elif self.file_format == "MODS":
            namespaces = {"mods": "http://www.loc.gov/mods/v3"}
        elif self.file_format == "RDF":
            namespaces = {
                            "srw": "http://www.loc.gov/zing/srw/",
                            "rdf": "http://www.w3.org/1999/02/22-rdf-syntax-ns#",
                            "dc": "http://purl.org/dc/elements/1.1/",
                            "dcterms": "http://purl.org/dc/terms/",
                            "dnbt": "https://d-nb.info/standards/elementset/dnb#",
                            "bibo": "http://purl.org/ontology/bibo/",
                            "rdau": "http://rdaregistry.info/Elements/u/",
                            "marcRole": "http://id.loc.gov/vocabulary/relators/",
                            "umbel": "http://umbel.org/umbel#",
                            "foaf": "http://xmlns.com/foaf/0.1/",
                            "wdrs": "http://www.w3.org/2007/05/powder-s#",
                            "owl": "http://www.w3.org/2002/07/owl#",
                            "xsd": "http://www.w3.org/2001/XMLSchema#",
                        }

        else:
            namespaces = {}

        for i, record in enumerate(self.records):
            data = {}

            for key, xpath in self.fields.items():

                if key == "Hochschulschriftenvermerk (alle)":
                    hss502a = record.xpath("marc:datafield[@tag='502']/marc:subfield[@code='a']/text()", namespaces=namespaces)
                    hss502b = record.xpath("marc:datafield[@tag='502']/marc:subfield[@code='b']/text()", namespaces=namespaces)
                    hss502c = record.xpath("marc:datafield[@tag='502']/marc:subfield[@code='c']/text()", namespaces=namespaces)
                    hss502d = record.xpath("marc:datafield[@tag='502']/marc:subfield[@code='d']/text()", namespaces=namespaces)
                    if hss502a:
                        data[key] = hss502a[0]
                    elif hss502b:
                        hss502b = hss502b[0]
                        if hss502c:
                            hss502c = hss502c[0]
                        else:
                            hss502c = ""

                        if hss502d:
                            hss502d = hss502d[0]
                        else:
                            hss502d = ""

                        data[key] = f"{hss502b}, {hss502c}, {hss502d}"
                    else:
                        data[key] = None
                    continue

                extracted_nodes = record.xpath(xpath, namespaces=namespaces)

                if extracted_nodes:
                    values = []
                    for node in extracted_nodes:
                        # Unterscheidung: Ist es ein reiner Text-String oder ein XML-Element?
                        if isinstance(node, str):
                            text_value = node.strip()
                        else:
                            text_value = (node.text or "").strip()

                        if text_value:
                            values.append(text_value)

                    data[key] = "; ".join(values) if values else None
                else:
                    data[key] = None

            if self.file_format == "MARC":
                data = {heading_to_name.get(key, key): value for key, value in data.items()}

            result.append(data)
            self.progress.emit(int((i + 1) / total * 100))

        self.finished.emit(result)


class LoadXMLWorker(QThread):
    finished = pyqtSignal(object, str, str)  # records, error_message

    def __init__(self, filename):
        super().__init__()
        self.filename = filename
        self.format = None

    def run(self):
        records = []

        MARC_NS = "http://www.loc.gov/MARC21/slim"
        DC_NS = "http://www.openarchives.org/OAI/2.0/oai_dc/"
        MODS_NS = "http://www.loc.gov/mods/v3"
        RDF_NS = "http://www.w3.org/1999/02/22-rdf-syntax-ns#"

        MARC_RECORD = f"{{{MARC_NS}}}record"
        DC_RECORD = f"{{{DC_NS}}}dc"
        MODS_RECORD = f"{{{MODS_NS}}}mods"
        RDF_RECORD = f"{{{RDF_NS}}}RDF"

        try:
            # iteratives Parsen, speichere nur Records
            for event, elem in etree.iterparse(
                    self.filename,
                    events=("end",),
                    tag=(MARC_RECORD, DC_RECORD, MODS_RECORD, RDF_RECORD)
            ):
                # deepcopy
                if elem.tag == MARC_RECORD:
                    if elem.get("type") is not None:
                        records.append(deepcopy(elem))
                        self.format = "MARC"
                elif elem.tag == DC_RECORD:
                    records.append(deepcopy(elem))
                    self.format = "DC"
                elif elem.tag == MODS_RECORD:
                    records.append(deepcopy(elem))
                    self.format = "MODS"
                elif elem.tag == RDF_RECORD:
                    records.append(deepcopy(elem))
                    self.format = "RDF"

                # Speicher freigeben
                elem.clear()
                while elem.getprevious() is not None:
                    del elem.getparent()[0]

            # Worker fertig → Records an GUI zurückgeben
            self.finished.emit(records, self.format, "")

        except Exception as e:
            # Bei fehlerhafter XML-Datei keine unvollständigen Daten übernehmen
            self.finished.emit([], None, str(e))
