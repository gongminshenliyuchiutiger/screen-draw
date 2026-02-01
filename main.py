import sys
from PyQt6.QtWidgets import QApplication, QSystemTrayIcon, QMenu
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon, QAction
from overlay import Overlay
from toolbar import Toolbar

class ScreenDrawApp:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.overlay = Overlay()
        # Set overlay as parent and add Window flag to keep it top-level but linked in Z-order
        self.toolbar = Toolbar(self.overlay)
        self.toolbar.setWindowFlags(self.toolbar.windowFlags() | Qt.WindowType.Window)
        self.overlay.parent_app = self # Give overlay a ref to sync toolbar
        
        # Connect signals
        self.toolbar.toolChanged.connect(self.overlay.set_tool)
        self.toolbar.colorChanged.connect(self.overlay.set_color)
        self.toolbar.thicknessChanged.connect(self.overlay.set_thickness)
        self.toolbar.clearCanvas.connect(self.overlay.clear)
        self.toolbar.undoSignal.connect(self.overlay.undo)
        self.toolbar.redoSignal.connect(self.overlay.redo)
        self.toolbar.saveSignal.connect(self.overlay.save_screenshot)
        self.toolbar.foldToggled.connect(self.overlay.setVisible)
        self.toolbar.exitApp.connect(self.quit_app)
        
        # Initial setup
        self.overlay.show()
        self.toolbar.show()
        self.toolbar.raise_()
        
        # Position toolbar at the bottom center
        screen_geometry = QApplication.primaryScreen().geometry()
        # Note: adjustSize() might be needed before calculating position
        self.toolbar.adjustSize()
        toolbar_width = self.toolbar.width()
        toolbar_height = self.toolbar.height()
        self.toolbar.move(
            (screen_geometry.width() - toolbar_width) // 2,
            screen_geometry.height() - toolbar_height - 100
        )
        
        self.setup_tray()

    def sync_toolbar(self, tool_name):
        # Map tool name to ID
        mapping = {
            "marker": self.toolbar.btn_marker,
            "highlighter": self.toolbar.btn_highlighter,
            "eraser": self.toolbar.btn_eraser,
            "move": self.toolbar.btn_move,
            "text": self.toolbar.btn_text,
            "line": self.toolbar.btn_line,
            "rect": self.toolbar.btn_rect,
            "circle": self.toolbar.btn_circle
        }
        if tool_name in mapping:
            mapping[tool_name].setChecked(True)

    def setup_tray(self):
        self.tray_icon = QSystemTrayIcon(QApplication.style().standardIcon(QApplication.style().StandardPixmap.SP_DialogHelpButton), self.app)
        menu = QMenu()
        
        exit_action = QAction("退出", self.app)
        exit_action.triggered.connect(self.quit_app)
        menu.addAction(exit_action)
        
        self.tray_icon.setContextMenu(menu)
        self.tray_icon.show()

    def quit_app(self):
        self.app.quit()

    def run(self):
        sys.exit(self.app.exec())

if __name__ == "__main__":
    app = ScreenDrawApp()
    app.run()
