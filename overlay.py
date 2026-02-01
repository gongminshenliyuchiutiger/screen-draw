from PyQt6.QtWidgets import QWidget, QApplication, QInputDialog, QLineEdit, QFileDialog
from PyQt6.QtCore import Qt, QPoint, QRect, pyqtSignal, QSize
from PyQt6.QtGui import QPainter, QPen, QColor, QBrush, QFont, QPixmap, QFontMetrics

class DrawingItem:
    def __init__(self, tool, color, thickness, opacity=255):
        self.tool = tool
        self.color = QColor(color)
        self.thickness = thickness
        self.opacity = opacity
        self.points = []
        self.start_point = None
        self.end_point = None
        self.text = ""
        self.font_size = thickness * 2
        self.selected = False

    def draw(self, painter):
        # Adjust pen based on tool
        thickness = self.thickness
        cap_style = Qt.PenCapStyle.RoundCap
        join_style = Qt.PenJoinStyle.RoundJoin
        
        if self.tool == "highlighter":
            painter.setOpacity(0.15) # Increased transparency (was 0.3)
            thickness = self.thickness * 2.1 # Reduced multiplier from 4.2 to 2.1 (50%)
        else:
            painter.setOpacity(self.opacity / 255.0)
            
        pen = QPen(self.color, thickness, Qt.PenStyle.SolidLine, cap_style, join_style)
        if self.selected:
            # Highlight selected item by increasing contrast or a very subtle thickness boost
            # But user requested "no dashed line", so let's just use SolidLine.
            # To make it visible, we can slightly increase thickness or keep it as is.
            # Given the request, just keeping it solid is safest.
            pass
        painter.setPen(pen)

        if self.tool in ["marker", "highlighter"]:
            if len(self.points) > 1:
                for i in range(len(self.points) - 1):
                    painter.drawLine(self.points[i], self.points[i+1])
        elif self.tool == "line":
            if self.start_point and self.end_point:
                painter.drawLine(self.start_point, self.end_point)
        elif self.tool == "rect":
            if self.start_point and self.end_point:
                painter.drawRect(QRect(self.start_point, self.end_point))
        elif self.tool == "circle":
            if self.start_point and self.end_point:
                painter.drawEllipse(QRect(self.start_point, self.end_point))
        elif self.tool == "text":
            if self.start_point:
                painter.setFont(QFont("Microsoft YaHei", int(self.font_size)))
                painter.drawText(self.start_point, self.text)

    def move_by(self, offset):
        if self.start_point: self.start_point += offset
        if self.end_point: self.end_point += offset
        self.points = [p + offset for p in self.points]

class Overlay(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setMouseTracking(True)
        self.setCursor(Qt.CursorShape.CrossCursor)
        
        # Text input widget
        self.text_input = QLineEdit(self)
        self.text_input.setObjectName("OverlayInput")
        self.text_input.hide()
        self.text_input.returnPressed.connect(self.finish_text_input)
        self.text_input.editingFinished.connect(self.finish_text_input)
        self.current_text_pos = QPoint()
        
        self.current_tool = "marker"
        self.current_color = "#ff0000"
        self.current_thickness = 10
        
        self.items = []
        self.redo_stack = []
        self.current_item = None
        self.selected_item = None
        self.last_mouse_pos = QPoint()
        
        self.setGeometry(QApplication.primaryScreen().geometry())

    def set_tool(self, tool):
        self.current_tool = tool
        if self.selected_item:
            self.selected_item.selected = False
            self.selected_item = None
            self.update()

        if tool == "eraser":
            self.setCursor(Qt.CursorShape.PointingHandCursor)
        elif tool == "move":
            self.setCursor(Qt.CursorShape.SizeAllCursor)
        elif tool == "text":
            self.setCursor(Qt.CursorShape.IBeamCursor)
        else:
            self.setCursor(Qt.CursorShape.CrossCursor)

    def set_color(self, color):
        self.current_color = color
        if self.selected_item:
            self.selected_item.color = QColor(color)
            self.update()

    def set_thickness(self, thickness):
        self.current_thickness = thickness
        
        # Dynamic resizing for active text input
        if self.text_input.isVisible():
            self.text_input.setFont(QFont("Microsoft YaHei", int(thickness * 3)))
            
        # Dynamic resizing for selected item
        if self.selected_item:
            self.selected_item.thickness = thickness
            if self.selected_item.tool == "text":
                self.selected_item.font_size = thickness * 3
            self.update()

    def undo(self):
        if self.items:
            self.redo_stack.append(self.items.pop())
            self.update()

    def redo(self):
        if self.redo_stack:
            self.items.append(self.redo_stack.pop())
            self.update()

    def clear(self):
        self.items = []
        self.redo_stack = []
        self.selected_item = None
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Fill with a nearly transparent color to capture mouse events on Windows
        painter.fillRect(self.rect(), QColor(0, 0, 0, 1))
        
        for item in self.items:
            item.draw(painter)
        
        if self.current_item:
            self.current_item.draw(painter)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.last_mouse_pos = event.pos()
            
            if self.current_tool == "eraser":
                self.erase_at(event.pos())
                return
            
            if self.current_tool == "move":
                self.selected_item = self.find_item_at(event.pos())
                if self.selected_item:
                    self.selected_item.selected = True
                    self.update()
                return
            
            if self.current_tool == "text":
                self.start_text_input(event.pos())
                return

            opacity = 255
            color = self.current_color
            
            if self.current_tool == "highlighter":
                color = "#ffff00" # yellow
                opacity = 80 # was 120

            self.current_item = DrawingItem(self.current_tool, color, self.current_thickness, opacity)
            self.current_item.start_point = event.pos()
            self.current_item.points.append(event.pos())
            self.update()

    def mouseMoveEvent(self, event):
        if self.current_tool == "eraser" and event.buttons() == Qt.MouseButton.LeftButton:
            self.erase_at(event.pos())
            return

        if self.current_tool == "move" and self.selected_item and event.buttons() == Qt.MouseButton.LeftButton:
            offset = event.pos() - self.last_mouse_pos
            self.selected_item.move_by(offset)
            self.last_mouse_pos = event.pos()
            self.update()
            return

        if self.current_item:
            if self.current_tool in ["marker", "highlighter"]:
                self.current_item.points.append(event.pos())
            else:
                self.current_item.end_point = event.pos()
            self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if self.current_item:
                self.items.append(self.current_item)
                self.redo_stack = []
                self.current_item = None
            
            if self.current_tool == "move" and self.selected_item:
                # self.selected_item.selected = False
                pass
                
            self.update()

    def find_item_at(self, pos):
        # Search backwards to find the top-most item
        for item in reversed(self.items):
            hit = False
            if item.tool in ["marker", "highlighter"]:
                for p in item.points:
                    if (p - pos).manhattanLength() < item.thickness + 10:
                        hit = True
                        break
            elif item.tool == "line":
                if self.is_near_line(item.start_point, item.end_point, pos, item.thickness + 10):
                    hit = True
            elif item.tool in ["rect", "circle"]:
                rect = QRect(item.start_point, item.end_point).normalized()
                if rect.adjusted(-10, -10, 10, 10).contains(pos):
                    hit = True
            elif item.tool == "text":
                # Use QFontMetrics for better hit detection
                metrics = QFontMetrics(QFont("Microsoft YaHei", int(item.font_size)))
                text_rect = metrics.boundingRect(item.text)
                # Adjust rect to the item's start point (baseline bottom-left by default)
                text_rect.moveBottomLeft(item.start_point)
                if text_rect.adjusted(-10, -10, 10, 10).contains(pos):
                    hit = True
            
            if hit:
                return item
        return None

    def erase_at(self, pos):
        item = self.find_item_at(pos)
        if item:
            self.items.remove(item)
            self.redo_stack.append(item)
            self.update()

    def is_near_line(self, p1, p2, p, threshold):
        if not p1 or not p2: return False
        line_vec = p2 - p1
        point_vec = p - p1
        line_len_sq = line_vec.x()**2 + line_vec.y()**2
        if line_len_sq == 0: return (p - p1).manhattanLength() < threshold
        
        t = (point_vec.x() * line_vec.x() + point_vec.y() * line_vec.y()) / line_len_sq
        t = max(0, min(1, t))
        projection = p1 + line_vec * t
        return (p - projection).manhattanLength() < threshold

    def save_screenshot(self):
        # Hide the toolbar and overlay before capture
        # If toolbar is child of overlay, hiding overlay might hide toolbar
        # But let's be explicit if we can access toolbar, or hide self
        self.hide()
        QApplication.processEvents() # Ensure it's hidden from screen
        
        screen = QApplication.primaryScreen()
        if not screen: 
            self.show()
            return
        
        pixmap = screen.grabWindow(0)
        
        # Show back
        self.show()
        
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        for item in self.items:
            item.draw(painter)
        painter.end()
        
        file_path, _ = QFileDialog.getSaveFileName(self, "保存截圖", "截圖.png", "PNG Files (*.png);;JPG Files (*.jpg)")
        if file_path:
            pixmap.save(file_path)

    def keyPressEvent(self, event):
        key = event.key()
        modifiers = event.modifiers()
        
        if modifiers == Qt.KeyboardModifier.ControlModifier:
            if key == Qt.Key.Key_Z:
                self.undo()
                return
            elif key == Qt.Key.Key_Y:
                self.redo()
                return
            elif key == Qt.Key.Key_S:
                self.save_screenshot()
                return
        
        # Tool shortcuts
        tool_map = {
            Qt.Key.Key_P: "marker",
            Qt.Key.Key_H: "highlighter",
            Qt.Key.Key_E: "eraser",
            Qt.Key.Key_M: "move",
            Qt.Key.Key_T: "text",
            Qt.Key.Key_L: "line",
            Qt.Key.Key_R: "rect",
            Qt.Key.Key_C: "circle"
        }
        
        if key in tool_map:
            new_tool = tool_map[key]
            self.set_tool(new_tool)
            # Find the toolbar and update its UI if possible
            # In a better architecture, we'd use a signal, but for now we'll rely on the app to sync
            # However, since the app connects signals, we should emit from toolbar ideally.
            # But overlay is where the tools are "set". Let's emit a signal from overlay if needed.
            # For now, let's just make the shortcuts work.
            if hasattr(self, 'parent_app') and self.parent_app:
                self.parent_app.sync_toolbar(new_tool)
        
        if key == Qt.Key.Key_Escape:
            if self.text_input.isVisible():
                self.text_input.hide()
                self.text_input.clear()
            else:
                self.clear()
        elif key == Qt.Key.Key_S and modifiers == Qt.KeyboardModifier.NoModifier:
             self.save_screenshot()

    def start_text_input(self, pos):
        self.text_input.move(pos)
        self.text_input.setFont(QFont("Microsoft YaHei", int(self.current_thickness * 3)))
        self.text_input.show()
        self.text_input.setFocus()
        self.current_text_pos = pos

    def finish_text_input(self):
        if self.text_input.isVisible():
            text = self.text_input.text()
            if text:
                item = DrawingItem("text", self.current_color, self.current_thickness)
                item.start_point = self.current_text_pos
                item.text = text
                item.font_size = self.current_thickness * 3
                self.items.append(item)
                self.redo_stack = []
            self.text_input.hide()
            self.text_input.clear()
            self.update()
