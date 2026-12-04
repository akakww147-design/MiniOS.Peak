#!/usr/bin/env python3
"""Optional standalone Kernel Browser powered by PySide6 Qt WebEngine."""
from __future__ import annotations

import sys
from urllib.parse import urlparse

from PySide6.QtCore import QUrl
from PySide6.QtWidgets import QApplication, QLineEdit, QMainWindow, QToolBar
from PySide6.QtGui import QAction
from PySide6.QtWebEngineWidgets import QWebEngineView


class Browser(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Kernel Browser — MiniOS Peak")
        self.resize(1180, 780)
        self.view = QWebEngineView()
        self.setCentralWidget(self.view)
        toolbar = QToolBar("Navigation")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)
        for label, slot in (("←", self.view.back), ("→", self.view.forward), ("⟳", self.view.reload), ("Home", self.home)):
            action = QAction(label, self)
            action.triggered.connect(slot)
            toolbar.addAction(action)
        self.address = QLineEdit()
        self.address.setPlaceholderText("Search or enter an https:// address")
        self.address.returnPressed.connect(self.navigate)
        toolbar.addWidget(self.address)
        go = QAction("Go", self)
        go.triggered.connect(self.navigate)
        toolbar.addAction(go)
        self.view.urlChanged.connect(lambda url: self.address.setText(url.toString()))
        self.view.loadStarted.connect(lambda: self.statusBar().showMessage("Loading…"))
        self.view.loadFinished.connect(lambda ok: self.statusBar().showMessage("Page loaded" if ok else "Page load failed", 4000))
        self.home()

    def home(self):
        self.view.setUrl(QUrl("https://www.google.com"))

    def navigate(self):
        text = self.address.text().strip()
        if not text:
            return
        if "://" not in text:
            if " " in text:
                from urllib.parse import quote_plus
                text = "https://www.google.com/search?q=" + quote_plus(text)
            else:
                text = "https://" + text
        parsed = urlparse(text)
        if parsed.scheme not in ("https", "http") or not parsed.netloc:
            self.statusBar().showMessage("Only http:// and https:// web addresses are supported", 5000)
            return
        self.view.setUrl(QUrl(text))


def main():
    app = QApplication(sys.argv)
    window = Browser()
    window.show()
    raise SystemExit(app.exec())


if __name__ == "__main__":
    main()
