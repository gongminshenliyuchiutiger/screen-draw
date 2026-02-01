from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QSlider, QColorDialog, QButtonGroup, QFrame
from PyQt6.QtCore import Qt, QPoint, pyqtSignal, QSize, QRectF
from PyQt6.QtGui import QPainterPath, QRegion
import ctypes
from styles import TOOLBAR_STYLE
import qtawesome as qta

class WindowsBlurHelper:
    @staticmethod
    def set_blur(hwnd):
        class AccentPolicy(ctypes.Structure):
            _fields_ = [
                ("AccentState", ctypes.c_uint),
                ("AccentFlags", ctypes.c_uint),
                ("GradientColor", ctypes.c_uint),
                ("AnimationId", ctypes.c_uint),
            ]

        class WindowCompositionAttributeData(ctypes.Structure):
            _fields_ = [
                ("Attribute", ctypes.c_uint),
                ("Data", ctypes.POINTER(AccentPolicy)),
                ("SizeOfData", ctypes.c_ulong),
            ]

        accent = AccentPolicy()
        accent.AccentState = 3  # ACCENT_ENABLE_BLURBEHIND
        
        data = WindowCompositionAttributeData()
        data.Attribute = 19  # WCA_ACCENT_POLICY
        data.Data = ctypes.pointer(accent)
        data.SizeOfData = ctypes.sizeof(accent)

        ctypes.windll.user32.SetWindowCompositionAttribute(hwnd, ctypes.byref(data))

        # Windows 11 rounded corners
        try:
            DWMWA_WINDOW_CORNER_PREFERENCE = 33
            DWMWCP_ROUND = 2
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd, 
                DWMWA_WINDOW_CORNER_PREFERENCE, 
                ctypes.byref(ctypes.c_int(DWMWCP_ROUND)), 
                4
            )
        except:
            pass

class Toolbar(QWidget):
    toolChanged = pyqtSignal(str)
    colorChanged = pyqtSignal(str)
    thicknessChanged = pyqtSignal(int)
    clearCanvas = pyqtSignal()
    saveSignal = pyqtSignal()
    foldToggled = pyqtSignal(bool)
    undoSignal = pyqtSignal()
    redoSignal = pyqtSignal()
    exitApp = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("Toolbar")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setStyleSheet(TOOLBAR_STYLE)
        self.setCursor(Qt.CursorShape.ArrowCursor) # Default cursor
        self.initUI()
        self._drag_pos = QPoint()
        
        # Apply blur effect after window is shown or created
        WindowsBlurHelper.set_blur(int(self.winId()))

    def resizeEvent(self, event):
        # Update mask to ensure rounded corners even with blur effect
        path = QPainterPath()
        path.addRoundedRect(QRectF(self.rect()), 20, 20)
        self.setMask(QRegion(path.toFillPolygon().toPolygon()))
        super().resizeEvent(event)

    def paintEvent(self, event):
        super().paintEvent(event)

    def initUI(self):
        # Main Layout: [Drag Handle] [Tools & Actions Container] [Fold Button]
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(8, 6, 8, 6)
        main_layout.setSpacing(4)
        
        # Drag Handle
        self.drag_icon = QLabel()
        self.drag_icon.setPixmap(qta.icon('fa5s.grip-lines-vertical', color='#888888').pixmap(QSize(10, 20)))
        self.drag_icon.setCursor(Qt.CursorShape.SizeAllCursor)
        self.drag_icon.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        main_layout.addWidget(self.drag_icon)

        # Tools & Actions Container (will be hidden when folded)
        self.tools_container = QWidget()
        self.container_layout = QVBoxLayout(self.tools_container)
        self.container_layout.setContentsMargins(0, 0, 0, 0)
        self.container_layout.setSpacing(0)
        self.container_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.tools_row = QWidget()
        self.tools_layout = QHBoxLayout(self.tools_row)
        self.tools_layout.setContentsMargins(4, 0, 4, 0)
        self.tools_layout.setSpacing(4)
        self.tools_layout.setAlignment(Qt.AlignmentFlag.AlignVCenter)

        # Tool Buttons
        self.btn_marker = self._create_tool_btn('fa5s.pencil-alt', "畫筆", True)
        self.btn_highlighter = self._create_tool_btn('fa5s.highlighter', "螢光筆")
        self.btn_eraser = self._create_tool_btn('fa5s.eraser', "橡皮擦")
        self.btn_move = self._create_tool_btn('fa5s.arrows-alt', "移動")
        self.btn_text = self._create_tool_btn('fa5s.font', "文本")
        self.btn_line = self._create_tool_btn('fa5s.slash', "線條")
        self.btn_rect = self._create_tool_btn('fa5s.square', "矩形")
        self.btn_circle = self._create_tool_btn('fa5s.circle', "圓形")

        # Button Group
        self.tool_group = QButtonGroup(self)
        for i, btn in enumerate([self.btn_marker, self.btn_highlighter, self.btn_eraser, self.btn_move, 
                                 self.btn_text, self.btn_line, self.btn_rect, self.btn_circle]):
            self.tool_group.addButton(btn, i)
        self.tool_group.setExclusive(True)
        
        self.btn_marker.clicked.connect(lambda: self.toolChanged.emit("marker"))
        self.btn_marker.setToolTip("畫筆 (P)")
        self.btn_highlighter.clicked.connect(lambda: self.toolChanged.emit("highlighter"))
        self.btn_highlighter.setToolTip("螢光筆 (H)")
        self.btn_eraser.clicked.connect(lambda: self.toolChanged.emit("eraser"))
        self.btn_eraser.setToolTip("橡皮擦 (E)")
        self.btn_move.clicked.connect(lambda: self.toolChanged.emit("move"))
        self.btn_move.setToolTip("移動 (M)")
        self.btn_text.clicked.connect(lambda: self.toolChanged.emit("text"))
        self.btn_text.setToolTip("文本 (T)")
        self.btn_line.clicked.connect(lambda: self.toolChanged.emit("line"))
        self.btn_line.setToolTip("直線 (L)")
        self.btn_rect.clicked.connect(lambda: self.toolChanged.emit("rect"))
        self.btn_rect.setToolTip("矩形 (R)")
        self.btn_circle.clicked.connect(lambda: self.toolChanged.emit("circle"))
        self.btn_circle.setToolTip("圓形 (C)")

        for btn in [self.btn_marker, self.btn_highlighter, self.btn_eraser, self.btn_move, 
                    self.btn_text, self.btn_line, self.btn_rect, self.btn_circle]:
            self.tools_layout.addWidget(btn)

        # Separator (White)
        line = QFrame()
        line.setFrameShape(QFrame.Shape.VLine)
        line.setFrameShadow(QFrame.Shadow.Plain)
        line.setStyleSheet("background-color: rgba(255, 255, 255, 255); width: 1px; margin: 4px 2px;")
        line.setFixedWidth(1)
        self.tools_layout.addWidget(line)

        # Quick Colors
        self.colors_layout = QHBoxLayout()
        self.colors_layout.setSpacing(2)
        quick_colors = ["#ff0000", "#00ff00", "#0000ff", "#ffff00", "#ffffff", "#000000"]
        for color_hex in quick_colors:
            color_btn = QPushButton()
            color_btn.setFixedSize(16, 16)
            color_btn.setStyleSheet(f"background-color: {color_hex}; border-radius: 8px; border: 1px solid rgba(255,255,255,50);")
            color_btn.clicked.connect(lambda checked, c=color_hex: self.colorChanged.emit(c))
            self.colors_layout.addWidget(color_btn)
        self.tools_layout.addLayout(self.colors_layout)

        # Removed btn_color to simplify
        
        # Thickness Settings
        self.thickness_container = QWidget()
        self.thickness_layout = QHBoxLayout(self.thickness_container)
        self.thickness_layout.setContentsMargins(0, 0, 0, 0)
        self.thickness_layout.setSpacing(4)

        self.thickness_slider = QSlider(Qt.Orientation.Horizontal)
        self.thickness_slider.setRange(1, 100)
        self.thickness_slider.setValue(10)
        self.thickness_slider.setMaximumWidth(60)
        self.thickness_slider.valueChanged.connect(self.update_thickness_preview)
        self.thickness_slider.valueChanged.connect(self.thicknessChanged.emit)

        self.btn_thickness_dec = QPushButton("-")
        self.btn_thickness_dec.setObjectName("ThicknessAdjButton")
        self.btn_thickness_dec.clicked.connect(lambda: self.thickness_slider.setValue(self.thickness_slider.value() - 2))
        
        self.btn_thickness_inc = QPushButton("+")
        self.btn_thickness_inc.setObjectName("ThicknessAdjButton")
        self.btn_thickness_inc.clicked.connect(lambda: self.thickness_slider.setValue(self.thickness_slider.value() + 2))

        self.thickness_preview = QLabel()
        self.thickness_preview.setObjectName("ThicknessPreview")
        self.thickness_preview.setFixedSize(20, 20)
        self.update_thickness_preview(10)
        
        self.thickness_layout.addWidget(self.btn_thickness_dec)
        self.thickness_layout.addWidget(self.thickness_slider)
        self.thickness_layout.addWidget(self.btn_thickness_inc)
        self.thickness_layout.addWidget(self.thickness_preview)

        self.btn_undo = self._create_action_btn('fa5s.undo', "撤銷 (Ctrl+Z)")
        self.btn_undo.clicked.connect(self.undoSignal.emit)
        self.btn_redo = self._create_action_btn('fa5s.redo', "重做 (Ctrl+Y)")
        self.btn_redo.clicked.connect(self.redoSignal.emit)
        self.btn_clear = self._create_action_btn('fa5s.trash-alt', "清除 (Esc)")
        self.btn_clear.clicked.connect(self.clearCanvas.emit)
        self.btn_save = self._create_action_btn('fa5s.save', "截圖 (S)")
        self.btn_save.clicked.connect(self.saveSignal.emit)
        self.btn_exit = self._create_action_btn('fa5s.times-circle', "退出", '#f44336')
        self.btn_exit.clicked.connect(self.exitApp.emit)

        self.tools_layout.addWidget(self.thickness_container)
        self.tools_layout.addWidget(self.btn_undo)
        self.tools_layout.addWidget(self.btn_redo)
        self.tools_layout.addWidget(self.btn_clear)
        self.tools_layout.addWidget(self.btn_save)
        self.tools_layout.addWidget(self.btn_exit)

        self.container_layout.addWidget(self.tools_row)

        # Copyright Label (Full)
        self.copyright_label = QLabel("Copyright © Liyuchiutiger Gongminshen")
        self.copyright_label.setObjectName("CopyrightLabel")
        self.copyright_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.copyright_label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.container_layout.addWidget(self.copyright_label)

        main_layout.addWidget(self.tools_container)

        # Fold Button
        self.btn_fold = QPushButton()
        self.btn_fold.setObjectName("FoldButton")
        self.btn_fold.setIcon(qta.icon('fa5s.chevron-left', color='#aaaaaa'))
        self.btn_fold.setIconSize(QSize(14, 14))
        self.btn_fold.setFixedSize(24, 24)
        self.btn_fold.setToolTip("摺疊")
        self.btn_fold.clicked.connect(self.toggle_fold)
        main_layout.addWidget(self.btn_fold)
        self.setLayout(main_layout)
        self.is_folded = False
        self.adjustSize()

    def _create_tool_btn(self, icon_name, tooltip, checkable=True):
        btn = QPushButton()
        btn.setIcon(qta.icon(icon_name, color='#ffffff'))
        btn.setIconSize(QSize(18, 18))
        btn.setToolTip(tooltip)
        btn.setCheckable(checkable)
        btn.setFixedSize(32, 32)
        return btn

    def _create_action_btn(self, icon_name, tooltip, color='#ffffff'):
        btn = QPushButton()
        btn.setIcon(qta.icon(icon_name, color=color))
        btn.setIconSize(QSize(18, 18))
        btn.setToolTip(tooltip)
        btn.setFixedSize(32, 32)
        return btn

    def toggle_fold(self):
        self.is_folded = not self.is_folded
        if self.is_folded:
            self.tools_container.hide()
            self.btn_fold.setIcon(qta.icon('fa5s.chevron-right', color='#aaaaaa'))
            self.btn_fold.setToolTip("展開")
        else:
            self.tools_container.show()
            self.btn_fold.setIcon(qta.icon('fa5s.chevron-left', color='#aaaaaa'))
            self.btn_fold.setToolTip("摺疊")
        
        self.foldToggled.emit(not self.is_folded) # Send signal to app
        
        # Ensure the mask and size are updated
        self.adjustSize()
        self.update_mask()

    def update_thickness_preview(self, value):
        # Center the circle based on size
        size = int(max(2, value))
        # Ensure it's a full circle using background color and border-radius on a square
        self.thickness_preview.setFixedSize(20, 20)
        self.thickness_preview.setStyleSheet(f"""
            QLabel {{
                background-color: white;
                border-radius: {size/2}px;
                min-width: {size}px;
                min-height: {size}px;
                max-width: {size}px;
                max-height: {size}px;
                margin: {(20-size)/2}px;
            }}
        """)

    def update_mask(self):

        path = QPainterPath()
        path.addRoundedRect(QRectF(self.rect()), 12, 12)
        self.setMask(QRegion(path.toFillPolygon().toPolygon()))

    def resizeEvent(self, event):
        self.update_mask()
        super().resizeEvent(event)


    # select_tool is now managed by QButtonGroup exclusivity and direct signal emission

    def choose_color(self):
        color = QColorDialog.getColor(parent=self)
        if color.isValid():
            self.colorChanged.emit(color.name())

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.pos()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()
