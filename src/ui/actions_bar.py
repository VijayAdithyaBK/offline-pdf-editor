"""
Bottom actions bar for Sejda-style PDF editor.
Contains Apply Changes, Download, Undo/Redo, and page indicator.
"""

from PySide6.QtWidgets import QWidget, QHBoxLayout, QPushButton, QLabel, QSpacerItem, QSizePolicy
from PySide6.QtCore import Qt, Signal
from src.ui.sejda_theme import *

class ActionsBar(QWidget):
    """Fixed bottom bar with primary actions."""
    
    # Signals
    apply_changes_clicked = Signal()
    download_clicked = Signal()
    undo_clicked = Signal()
    redo_clicked = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(ACTIONS_BAR_HEIGHT)
        self.setStyleSheet(ACTIONS_BAR_STYLE)
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup the layout and widgets."""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 10, 20, 10)
        layout.setSpacing(15)
        
        # Left side: Undo/Redo
        self.undo_btn = QPushButton("← Undo")
        self.undo_btn.setStyleSheet(BUTTON_SECONDARY_STYLE)
        self.undo_btn.clicked.connect(self.undo_clicked.emit)
        layout.addWidget(self.undo_btn)
        
        self.redo_btn = QPushButton("Redo →")
        self.redo_btn.setStyleSheet(BUTTON_SECONDARY_STYLE)
        self.redo_btn.clicked.connect(self.redo_clicked.emit)
        layout.addWidget(self.redo_btn)
        
        # Spacer
        layout.addSpacerItem(QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))
        
        # Center: Page indicator
        self.page_label = QLabel("Page 1 of 1")
        self.page_label.setStyleSheet(f"color: {TEXT_SECONDARY}; font-size: {FONT_SIZE_NORMAL}px;")
        layout.addWidget(self.page_label)
        
        # Spacer
        layout.addSpacerItem(QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))
        
        # Right side: Download only (no Apply Changes)
        self.download_btn = QPushButton("Download")
        self.download_btn.setStyleSheet(BUTTON_PRIMARY_STYLE)
        self.download_btn.clicked.connect(self.download_clicked.emit)
        layout.addWidget(self.download_btn)
    
    def set_page_info(self, current_page, total_pages):
        """Update the page indicator."""
        self.page_label.setText(f"Page {current_page} of {total_pages}")
    
    def set_undo_enabled(self, enabled):
        """Enable/disable undo button."""
        self.undo_btn.setEnabled(enabled)
    
    def set_redo_enabled(self, enabled):
        """Enable/disable redo button."""
        self.redo_btn.setEnabled(enabled)
