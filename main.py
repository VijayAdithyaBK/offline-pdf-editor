import sys
from PySide6.QtWidgets import QApplication, QMainWindow, QFileDialog, QVBoxLayout, QWidget, QStackedWidget
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtCore import Qt

from src.pdf_core import PDFDocument
from src.ui.viewer import PDFViewer
from src.ui.toolbar import SejdaToolbar
from src.ui.actions_bar import ActionsBar
from src.ui.home_screen import HomeScreen
from src.ui.pdf_tools import MergePDFWidget, ConvertImagesPDFWidget, UnlockPDFWidget
from src.ui.sejda_theme import *

class EditorWidget(QWidget):
    """Container for the PDF editor (toolbar + viewer + actions bar)."""
    def __init__(self, main_window=None, parent=None):
        super().__init__(parent)
        self.main_window = main_window
        self.pdf_doc = PDFDocument()
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup editor UI components."""
        # Apply luxury theme
        self.setStyleSheet(f"background-color: {BG_PEARL};")
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Toolbar
        self.toolbar = SejdaToolbar()
        self.toolbar.tool_activated.connect(self._handle_tool_activation)
        self.toolbar.text_properties_changed.connect(self._handle_text_properties)
        self.toolbar.annotation_selected.connect(self._handle_annotation)
        layout.addWidget(self.toolbar)
        
        # PDF Viewer (canvas)
        self.viewer = PDFViewer()
        self.viewer.setStyleSheet(f"background-color: {BG_CANVAS};")
        layout.addWidget(self.viewer, 1)
        
        # Actions Bar
        self.actions_bar = ActionsBar()
        self.actions_bar.download_clicked.connect(self.save_file)
        self.actions_bar.undo_clicked.connect(self._handle_undo)
        self.actions_bar.redo_clicked.connect(self._handle_redo)
        layout.addWidget(self.actions_bar)
    
    def load_pdf(self, file_path):
        """Load a PDF file into the editor."""
        self.pdf_doc.load(file_path)
        self.viewer.set_document(self.pdf_doc)
        self._update_page_info()
        self._update_undo_redo_state()
    
    def _handle_tool_activation(self, tool_name):
        """Handle tool activation from toolbar."""
        mode_map = {
            "TEXT": "text",
            "WHITEOUT": "whiteout",
            "REDACT": "redact",
            "HIGHLIGHT": "highlight",
            "ZOOM_IN": None,
            "ZOOM_OUT": None,
            "ZOOM_RESET": None
        }
        
        if tool_name == "ZOOM_IN":
            self.viewer.zoom_in()
        elif tool_name == "ZOOM_OUT":
            self.viewer.zoom_out()
        elif tool_name == "ZOOM_RESET":
            self.viewer.reset_zoom()
        else:
            mode = mode_map.get(tool_name, "view")
            if mode:
                self.viewer.set_mode(mode)
    
    def _handle_text_properties(self, properties):
        """Handle text property changes from toolbar."""
        self.viewer.text_properties = properties
    
    def _handle_annotation(self, annotation_type, color):
        """Handle annotation tool selection."""
        mode = annotation_type
        self.viewer.set_mode(mode)
        self.viewer.annotation_color = color
    
    def _handle_undo(self):
        """Handle undo action."""
        self.viewer.undo()
        self._update_undo_redo_state()
    
    def _handle_redo(self):
        """Handle redo action."""
        self.viewer.redo()
        self._update_undo_redo_state()
    
    def _update_undo_redo_state(self):
        """Update enabled state of undo/redo buttons."""
        if hasattr(self.viewer, 'undo_manager'):
            can_undo = len(self.viewer.undo_manager.undo_stack) > 0
            can_redo = len(self.viewer.undo_manager.redo_stack) > 0
            self.actions_bar.set_undo_enabled(can_undo)
            self.actions_bar.set_redo_enabled(can_redo)
    
    def _update_page_info(self):
        """Update page indicator in actions bar."""
        if self.pdf_doc and self.pdf_doc.doc:
            total_pages = self.pdf_doc.page_count()
            self.actions_bar.set_page_info(1, total_pages)
    
    def save_file(self):
        """Save the PDF file."""
        if not self.pdf_doc or not self.pdf_doc.doc:
            return
        
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Save PDF", "", "PDF Files (*.pdf)"
        )
        if file_path:
            self.pdf_doc.save(file_path)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PDF Editor")
        self.resize(1200, 800)
        
        self._setup_ui()
        self._create_menu()
    
    def _setup_ui(self):
        """Setup the main UI with stacked widget."""
        # Apply luxury light theme to entire application
        self.setStyleSheet(f"""
            QMainWindow {{
                background-color: {BG_PEARL};
            }}
            QWidget {{
                background-color: {BG_PEARL};
                color: {TEXT_PRIMARY};
            }}
            QMenuBar {{
                background-color: {BG_IVORY};
                color: {TEXT_PRIMARY};
                border-bottom: 1px solid {BORDER_LIGHT};
            }}
            QMenuBar::item:selected {{
                background-color: {BG_CHAMPAGNE};
            }}
            QMenu {{
                background-color: {BG_IVORY};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER_LIGHT};
            }}
            QMenu::item:selected {{
                background-color: {ACCENT_GOLD};
                color: {TEXT_WHITE};
            }}
        """)
        
        # Central stacked widget for navigation
        self.stack = QStackedWidget()
        self.stack.setStyleSheet(f"background-color: {BG_PEARL};")
        self.setCentralWidget(self.stack)
        
        # Home screen
        self.home_screen = HomeScreen()
        self.home_screen.tool_selected.connect(self._handle_tool_selection)
        self.stack.addWidget(self.home_screen)
        
        # Editor widget
        self.editor_widget = EditorWidget(main_window=self)
        self.editor_widget.toolbar.tool_activated.connect(self._handle_home_button)
        self.stack.addWidget(self.editor_widget)
        
        # Tool widgets
        self.merge_widget = MergePDFWidget()
        self.merge_widget.home_clicked.connect(lambda: self.stack.setCurrentWidget(self.home_screen))
        self.stack.addWidget(self.merge_widget)
        
        self.convert_widget = ConvertImagesPDFWidget()
        self.convert_widget.home_clicked.connect(lambda: self.stack.setCurrentWidget(self.home_screen))
        self.stack.addWidget(self.convert_widget)
        
        self.unlock_widget = UnlockPDFWidget()
        self.unlock_widget.home_clicked.connect(lambda: self.stack.setCurrentWidget(self.home_screen))
        self.stack.addWidget(self.unlock_widget)
        
        # Start with home screen
        self.stack.setCurrentWidget(self.home_screen)
    
    def _create_menu(self):
        """Create menu bar."""
        menu = self.menuBar()
        
        # File Menu
        file_menu = menu.addMenu("&File")
        
        home_action = QAction("&Home", self)
        home_action.setShortcut("Ctrl+H")
        home_action.triggered.connect(lambda: self.stack.setCurrentWidget(self.home_screen))
        file_menu.addAction(home_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("&Exit", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
    
    def _handle_home_button(self, tool_name):
        """Handle home button click from toolbar."""
        if tool_name == "HOME":
            self.stack.setCurrentWidget(self.home_screen)
    
    def _handle_tool_selection(self, tool_name):
        """Handle tool selection from home screen."""
        if tool_name == "edit":
            # Open file dialog for editing
            file_path, _ = QFileDialog.getOpenFileName(
                self, "Open PDF", "", "PDF Files (*.pdf)"
            )
            if file_path:
                self.editor_widget.load_pdf(file_path)
                self.stack.setCurrentWidget(self.editor_widget)
        
        elif tool_name == "merge":
            self.stack.setCurrentWidget(self.merge_widget)
        
        elif tool_name == "convert":
            self.stack.setCurrentWidget(self.convert_widget)
        
        elif tool_name == "unlock":
            self.stack.setCurrentWidget(self.unlock_widget)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

