from PySide6.QtWidgets import QLabel, QLineEdit
from PySide6.QtGui import QPainter, QPen, QColor, QFont
from PySide6.QtCore import Qt, QRect, Signal, QEvent

class OverlayEditor(QLineEdit):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFrame(False)
        # Always opaque white background to hide underlying text
        self.setStyleSheet("""
            QLineEdit {
                background-color: white;
                border: none;
                color: black;
                padding: 2px;
            }
        """)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        
        # For dragging
        self.dragging = False
        self.drag_start_pos = None

    def focusOutEvent(self, event):
        self.editingFinished.emit()
        super().focusOutEvent(event)
    
    def mousePressEvent(self, event):
        # Use Ctrl+Click to start dragging, otherwise normal text editing
        if event.modifiers() == Qt.KeyboardModifier.ControlModifier and event.button() == Qt.MouseButton.LeftButton:
            self.dragging = True
            self.drag_start_pos = event.globalPosition().toPoint()
            event.accept()
        else:
            super().mousePressEvent(event)
    
    def mouseMoveEvent(self, event):
        if self.dragging and event.buttons() == Qt.MouseButton.LeftButton:
            # Calculate movement delta
            delta = event.globalPosition().toPoint() - self.drag_start_pos
            # Move the widget
            self.move(self.pos() + delta)
            # Update drag start for next move
            self.drag_start_pos = event.globalPosition().toPoint()
            event.accept()
        else:
            super().mouseMoveEvent(event)
    
    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.dragging:
            self.dragging = False
            event.accept()
        else:
            super().mouseReleaseEvent(event)


class PDFPageLabel(QLabel):
    text_position_clicked = Signal(int, int)
    # Signal: (line_obj, new_text)
    text_line_edited = Signal(object, str)
    # Signal: (mode) - for auto-applying annotations
    auto_apply_requested = Signal(str)

    def __init__(self, page_index, parent=None):
        super().__init__(parent)
        self.page_index = page_index
        self.start_pos = None
        self.current_pos = None
        self.is_selecting = False
        self.rects_to_draw = [] 
        self.mode = "view" 
        
        # Text Structure (now LINES)
        self.text_lines = []     
        self.selected_lines = [] 
        self.zoom_level = 1.0
        
        self.active_editor = None

    def set_text_structure(self, lines, zoom_level):
        self.text_lines = lines
        self.zoom_level = zoom_level

    def set_mode(self, mode):
        self.mode = mode
        if mode == "view":
            self.setCursor(Qt.CursorShape.IBeamCursor)
        elif mode in ["redact", "highlight", "whiteout", "strikeout", "underline"]:
            self.setCursor(Qt.CursorShape.CrossCursor)
        elif mode == "text":
            self.setCursor(Qt.CursorShape.IBeamCursor)
            
        # Close any active editor when switching modes
        if self.active_editor:
            self.active_editor.close()
            self.active_editor = None
            self.active_editor = None

    def mousePressEvent(self, event):
        if self.mode in ["view", "redact", "highlight", "whiteout", "strikeout", "underline"] and event.button() == Qt.MouseButton.LeftButton:
            self.is_selecting = True
            self.start_pos = event.position().toPoint()
            self.current_pos = self.start_pos
            self.selected_lines = [] 
            self.update()
        elif self.mode == "text" and event.button() == Qt.MouseButton.LeftButton:
            pos = event.position().toPoint()
            clicked_line = self._hit_test_line(pos)
            if clicked_line:
                self._spawn_editor(clicked_line)
            else:
                self.text_position_clicked.emit(pos.x(), pos.y())
        else:
            super().mousePressEvent(event)

    def _spawn_editor(self, line_obj):
        if self.active_editor:
            self.active_editor.close()
            
        # Calc geometry
        sx0, sy0, sx1, sy1 = line_obj['bbox']
        vx0, vy0, vx1, vy1 = sx0 * self.zoom_level, sy0 * self.zoom_level, sx1 * self.zoom_level, sy1 * self.zoom_level
        rect = QRect(int(vx0), int(vy0), int(vx1-vx0), int(vy1-vy0))
        
        # Create editor
        self.active_editor = OverlayEditor(self)
        self.active_editor.setText(line_obj['text'])
        self.active_editor.setGeometry(rect)
        
        # Match original text font and size
        font_family = line_obj.get('font', 'Arial')
        # Extract base font name (remove variants like 'Bold', 'Italic')
        if '-' in font_family:
            font_family = font_family.split('-')[0]
        
        font_size = int(line_obj.get('size', 12) * self.zoom_level)
        font = QFont(font_family, font_size)
        self.active_editor.setFont(font)
        
        # Get text color
        color_tuple = line_obj.get('color', (0, 0, 0))
        if isinstance(color_tuple, (list, tuple)) and len(color_tuple) >= 3:
            # Convert from 0-1 range to 0-255
            r = int(color_tuple[0] * 255) if color_tuple[0] <= 1 else int(color_tuple[0])
            g = int(color_tuple[1] * 255) if color_tuple[1] <= 1 else int(color_tuple[1])
            b = int(color_tuple[2] * 255) if color_tuple[2] <= 1 else int(color_tuple[2])
            
            # Update stylesheet with matched color and fully opaque background
            self.active_editor.setStyleSheet(f"""
                QLineEdit {{
                    background-color: white;
                    border: none;
                    color: rgb({r}, {g}, {b});
                    padding: 2px;
                }}
            """)
        
        self.active_editor.show()
        self.active_editor.setFocus()
        self.active_editor.selectAll()
        
        # Connect finish - avoid duplicate connections
        try:
            self.active_editor.editingFinished.disconnect()
        except:
            pass
        self.active_editor.editingFinished.connect(lambda: self._commit_edit(line_obj, self.active_editor))

    def _commit_edit(self, line_obj, editor):
        if not editor or not editor.isVisible(): return
        new_text = editor.text()
        if new_text != line_obj['text']:
            self.text_line_edited.emit(line_obj, new_text)
        
        editor.close()
        if self.active_editor == editor:
            self.active_editor = None

    def mouseMoveEvent(self, event):
        if self.is_selecting:
            self.current_pos = event.position().toPoint()
            self._update_text_selection()
            self.update()
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if self.is_selecting and event.button() == Qt.MouseButton.LeftButton:
            self.is_selecting = False
            
            # Auto-apply annotations immediately if in annotation mode
            if self.mode in ["redact", "highlight", "whiteout", "strikeout", "underline"] and self.selected_lines:
                # Emit signal to apply changes immediately
                self.auto_apply_requested.emit(self.mode)
            
            self.update()
        else:
            super().mouseReleaseEvent(event)
    
    def get_selected_text(self):
        return "\n".join([l['text'] for l in self.selected_lines]) # Join with newline for lines

    def _hit_test_line(self, pos):
        x, y = pos.x(), pos.y()
        for line in self.text_lines:
            sx0, sy0, sx1, sy1 = line['bbox']
            vx0, vy0, vx1, vy1 = sx0 * self.zoom_level, sy0 * self.zoom_level, sx1 * self.zoom_level, sy1 * self.zoom_level
            
            if vx0 <= x <= vx1 and vy0 <= y <= vy1:
                return line
        return None

    def _update_text_selection(self):
        if not self.start_pos or not self.current_pos:
            return
            
        selection_rect = QRect(self.start_pos, self.current_pos).normalized()
        
        self.selected_lines = []
        for line in self.text_lines:
            sx0, sy0, sx1, sy1 = line['bbox']
            vx0, vy0, vx1, vy1 = sx0 * self.zoom_level, sy0 * self.zoom_level, sx1 * self.zoom_level, sy1 * self.zoom_level
            
            line_rect = QRect(int(vx0), int(vy0), int(vx1-vx0), int(vy1-vy0))
            if selection_rect.intersects(line_rect):
                self.selected_lines.append(line)

    def paintEvent(self, event):
        super().paintEvent(event) 
        
        painter = QPainter(self)
        
        if self.mode == "redact":
            fill_color = QColor(255, 0, 0, 50)
            stroke_color = Qt.GlobalColor.red
        elif self.mode == "highlight":
            fill_color = QColor(255, 255, 0, 50)
            stroke_color = Qt.GlobalColor.yellow
        elif self.mode == "whiteout":
            fill_color = QColor(255, 255, 255, 200)  # More opaque white
            stroke_color = Qt.GlobalColor.lightGray
        else: # view mode
            fill_color = QColor(0, 0, 255, 50)
            stroke_color = Qt.GlobalColor.transparent

        painter.setBrush(fill_color)
        painter.setPen(Qt.PenStyle.NoPen)
        for line in self.selected_lines:
            sx0, sy0, sx1, sy1 = line['bbox']
            vx0, vy0, vx1, vy1 = sx0 * self.zoom_level, sy0 * self.zoom_level, sx1 * self.zoom_level, sy1 * self.zoom_level
            painter.drawRect(QRect(int(vx0), int(vy0), int(vx1-vx0), int(vy1-vy0)))

        # confirmed rects
        if self.mode != "view": 
             painter.setPen(QPen(stroke_color, 2))
             painter.setBrush(Qt.BrushStyle.NoBrush)
             for rect in self.rects_to_draw:
                  painter.drawRect(rect)
        
        if self.is_selecting and self.start_pos and self.current_pos:
            rect = QRect(self.start_pos, self.current_pos).normalized()
            painter.setPen(QPen(Qt.GlobalColor.blue, 1, Qt.PenStyle.DashLine))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRect(rect)
