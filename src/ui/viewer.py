from PySide6.QtWidgets import QScrollArea, QVBoxLayout, QWidget, QInputDialog, QApplication, QMenu
from PySide6.QtGui import QClipboard, QAction, QKeySequence, QPixmap
from PySide6.QtCore import Qt, Signal
from src.ui.page_label import PDFPageLabel
from src.ui.sejda_theme import *
from src.undo_manager import UndoManager

class PDFViewer(QScrollArea):
    def __init__(self):
        super().__init__()
        # ... (init unchanged) ...
        self.setWidgetResizable(True)
        # Darkish background for the scroll area
        # Canvas (PDF viewing area) - luxury pearl background
        self.setStyleSheet(f"""
            QScrollArea {{
                background-color: {BG_PEARL};
                border: none;
            }}
            QWidget {{
                background-color: {BG_PEARL};
            }}
        """)
        # Container widget for holding pages
        self.container = QWidget()
        self.container.setStyleSheet("background-color: transparent;")
        self.setWidget(self.container)

        self.layout = QVBoxLayout(self.container)
        self.layout.setSpacing(20)  # Gap between pages
        self.layout.setAlignment(Qt.AlignmentFlag.AlignHCenter)

        self.zoom_level = 1.0
        self.doc = None
        self.mode = "view" 
        self.undo_manager = UndoManager()
        
        # Context Menu
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)

    def keyPressEvent(self, event):
        # Handle Copy Shortcut (Ctrl+C)
        if event.matches(QKeySequence.StandardKey.Copy) or (event.modifiers() == Qt.KeyboardModifier.ControlModifier and event.key() == Qt.Key.Key_C):
            self.copy_selection()
        else:
            super().keyPressEvent(event)
            
    def show_context_menu(self, pos):
        menu = QMenu(self)
        copy_action = QAction("Copy", self)
        copy_action.triggered.connect(self.copy_selection)
        menu.addAction(copy_action)
        menu.exec_(self.mapToGlobal(pos))

    def copy_selection(self):
        full_text = []
        for i in range(self.layout.count()):
            widget = self.layout.itemAt(i).widget()
            if isinstance(widget, PDFPageLabel):
                selected_text = widget.get_selected_text()
                if selected_text:
                    full_text.append(selected_text)
                    # Clear selection after copy? Standard behavior usually keeps visual selection.
                    # widget.selected_chars = []
                    # widget.update()
        
        if full_text:
            text_to_copy = "\n".join(full_text)
            QApplication.clipboard().setText(text_to_copy)
            print(f"Copied to clipboard: {text_to_copy[:20]}...")

    # ... (set_document, zoom methods, getters) ...

    def set_document(self, pdf_doc):
        self.doc = pdf_doc
        self.undo_manager.undo_stack.clear()
        self.undo_manager.push_state(self.doc.get_bytes())
        self.refresh_view()

    def undo(self):
        if not self.doc: return
        prev_state = self.undo_manager.undo(self.doc.get_bytes())
        if prev_state:
            self.doc.load_from_bytes(prev_state)
            self.refresh_view()

    def redo(self):
        if not self.doc: return
        next_state = self.undo_manager.redo(self.doc.get_bytes())
        if next_state:
            self.doc.load_from_bytes(next_state)
            self.refresh_view()

    def zoom_in(self):
        self.zoom_level += 0.1
        self.refresh_view()

    def zoom_out(self):
        self.zoom_level = max(0.2, self.zoom_level - 0.1)
        self.refresh_view()

    def reset_zoom(self):
        self.zoom_level = 1.0
        self.refresh_view()

    def set_mode(self, mode):
        self.mode = mode
        for i in range(self.layout.count()):
            widget = self.layout.itemAt(i).widget()
            if isinstance(widget, PDFPageLabel):
                widget.set_mode(self.mode)

    def toggle_redact_mode(self, enabled):
        self.set_mode("redact" if enabled else "view")

    def toggle_highlight_mode(self, enabled):
        self.set_mode("highlight" if enabled else "view")

    def toggle_text_mode(self, enabled):
        self.set_mode("text" if enabled else "view")

    def handle_text_click(self, page_index, x, y):
        if not self.doc:
            return

        text, ok = QInputDialog.getText(self, "Insert Text", "Enter text to insert:")
        if ok and text:
            # Capture state BEFORE modification
            self.undo_manager.push_state(self.doc.get_bytes())
            
            # Convert to PDF coordinates
            pdf_x = x / self.zoom_level
            pdf_y = y / self.zoom_level
            
            # Simple default font size 12
            self.doc.insert_text(page_index, (pdf_x, pdf_y), text, fontsize=12)
            self.refresh_view()

    def apply_current_redactions(self):
        if not self.doc: return
        selections = self._get_current_selections()
        if selections:
            self.undo_manager.push_state(self.doc.get_bytes())
            self.doc.apply_redactions(selections)
            self.refresh_view()

    def apply_current_highlights(self):
        if not self.doc: return
        selections = self._get_current_selections()
        if selections:
            self.undo_manager.push_state(self.doc.get_bytes())
            # Use stored annotation_color if available
            color = getattr(self, 'annotation_color', 'yellow')
            self.doc.apply_highlights(selections, color)
            self.refresh_view() 
    
    def apply_current_whiteouts(self):
        """Apply whiteout (white-fill redactions) to selected areas."""
        if not self.doc: return
        selections = self._get_current_selections()
        if selections:
            self.undo_manager.push_state(self.doc.get_bytes())
            self.doc.apply_whiteouts(selections)
            self.refresh_view()
    
    def apply_current_strikeouts(self):
        """Apply strikeout annotations to selected areas."""
        if not self.doc: return
        selections = self._get_current_selections()
        if selections:
            self.undo_manager.push_state(self.doc.get_bytes())
            self.doc.apply_strikeouts(selections)
            self.refresh_view()
    
    def apply_current_underlines(self):
        """Apply underline annotations to selected areas."""
        if not self.doc: return
        selections = self._get_current_selections()
        if selections:
            self.undo_manager.push_state(self.doc.get_bytes())
            self.doc.apply_underlines(selections)
            self.refresh_view() 

    # ... (apply_current_redactions/highlights unchanged) ...

    def _get_current_selections(self):
        # This now collects LINES
        selections = []
        for i in range(self.layout.count()):
            widget = self.layout.itemAt(i).widget()
            if isinstance(widget, PDFPageLabel):
                # Process Selected Lines
                for line in widget.selected_lines:
                    selections.append((widget.page_index, line['bbox']))
                
                widget.selected_lines = []
                widget.is_selecting = False
                widget.update()
        return selections

    def refresh_view(self):
        # Clear existing pages
        while self.layout.count():
            child = self.layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        if not self.doc:
            return

        # Render all pages
        for i in range(self.doc.page_count()):
            pixmap = self.doc.get_page_pixmap(i, self.zoom_level)
            text_lines = self.doc.get_text_objects(i) # Get lines

            if pixmap:
                label = PDFPageLabel(i)
                label.setPixmap(pixmap)
                label.set_text_structure(text_lines, self.zoom_level) 
                
                label.setStyleSheet("border: 1px solid #76797C; background-color: white;")
                label.set_mode(self.mode)
                
                # Connect signals
                label.text_position_clicked.connect(lambda x, y, idx=i: self.handle_text_click(idx, x, y))
                # New inline edit signal
                label.text_line_edited.connect(lambda line_obj, text, idx=i: self.handle_line_edit(idx, line_obj, text))
                # Auto-apply signal for instant annotation
                label.auto_apply_requested.connect(lambda mode, idx=i: self.handle_auto_apply(idx, mode))
                
                self.layout.addWidget(label)

    def handle_auto_apply(self, page_index, mode):
        """Handle auto-application of annotations on selection."""
        if mode == "redact":
            self.apply_current_redactions()
        elif mode == "highlight":
            self.apply_current_highlights()
        elif mode == "whiteout":
            self.apply_current_whiteouts()
        elif mode == "strikeout":
            self.apply_current_strikeouts()
        elif mode == "underline":
            self.apply_current_underlines()

    def handle_line_edit(self, page_index, line_obj, new_text):
        # Called when OverlayEditor finishes editing in-place
        self.undo_manager.push_state(self.doc.get_bytes())
        self.doc.edit_text_line(page_index, line_obj, new_text)
        self.refresh_view()
