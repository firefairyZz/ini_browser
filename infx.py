import sys
from PyQt5.QtWidgets import QApplication
from Programs.main_window import IniBrowser

def main():
    app = QApplication(sys.argv)
    initial_file = None
    if len(sys.argv) > 1:
        initial_file = sys.argv[1]
    browser = IniBrowser(initial_file=initial_file)
    browser.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()