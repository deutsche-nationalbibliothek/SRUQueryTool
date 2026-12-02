import sys
from PyQt5.QtWidgets import QApplication
from app.ui_layout import DNBLapp

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = DNBLapp()
    window.show()
    sys.exit(app.exec_())
