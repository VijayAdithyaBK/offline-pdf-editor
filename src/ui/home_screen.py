"""
Luxury Home Screen with elegant card design
"""

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QPushButton, 
                                QGridLayout, QGraphicsDropShadowEffect, QFrame)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QColor
from src.ui.sejda_theme import *

class HomeScreen(QWidget):
    """Luxury home screen with premium card design."""
    
    tool_selected = Signal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(get_gradient_background())
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup elegant home screen layout."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(SPACING_XXLARGE, SPACING_XXLARGE, 
                                  SPACING_XXLARGE, SPACING_XXLARGE)
        layout.setSpacing(SPACING_XLARGE)
        
        # Elegant header
        header = QLabel("PDF Editor")
        header.setFont(QFont(FONT_FAMILY, FONT_SIZE_HEADER, QFont.Weight.DemiBold))
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.setStyleSheet(get_header_title_style())
        layout.addWidget(header)
        
        # Refined subtitle
        subtitle = QLabel("Select a tool to begin")
        subtitle.setFont(QFont(FONT_FAMILY, FONT_SIZE_MEDIUM))
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet(get_subtitle_style())
        layout.addWidget(subtitle)
        
        # Premium cards grid
        grid = QGridLayout()
        grid.setSpacing(SPACING_LARGE)
        
        # Tool definitions with elegant accents
        tools = [
            ("edit", "Edit PDF", "Annotate and modify documents", "✏️", ACCENT_CORAL),
            ("merge", "Merge PDFs", "Combine multiple files", "📚", ACCENT_MINT),
            ("convert", "Images to PDF", "Convert images to PDFs", "🖼️", ACCENT_AMBER),
            ("unlock", "Unlock PDF", "Remove passwords", "🔓", ACCENT_LAVENDER)
        ]
        
        for idx, (tool_id, title, desc, icon, accent) in enumerate(tools):
            card = self._create_luxury_card(tool_id, title, desc, icon, accent)
            grid.addWidget(card, idx // 2, idx % 2)
        
        layout.addLayout(grid)
        layout.addStretch()
    
    def _create_luxury_card(self, tool_id, title, description, icon, accent_color):
        """Create a premium, elegant card."""
        # Frame container for shadow
        container = QFrame()
        container.setFixedSize(380, 200)
        container.setStyleSheet("background: transparent; border: none;")
        
        # Actual card button
        card = QPushButton(container)
        card.setGeometry(0, 0, 380, 200)
        card.setCursor(Qt.CursorShape.PointingHandCursor)
        
        # Premium card styling
        card.setStyleSheet(f"""
            QPushButton {{
                background-color: {BG_IVORY};
                border-radius: {BORDER_RADIUS_LARGE}px;
                border: 2px solid {BORDER_LIGHT};
                padding: {SPACING_LARGE}px;
                text-align: left;
            }}
            QPushButton:hover {{
                border: 2px solid {accent_color};
                background-color: {BG_CHAMPAGNE};
            }}
        """)
        
        # Soft luxurious shadow
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(24)
        shadow.setColor(QColor(0, 0, 0, 30))  # Black with 30 alpha
        shadow.setOffset(0, 4)
        container.setGraphicsEffect(shadow)
        
        # Card content
        content = QWidget(card)
        content.setStyleSheet("background: transparent;")
        content.setGeometry(SPACING_LARGE, SPACING_LARGE, 340, 160)
        
        # Elegant icon
        icon_label = QLabel(icon, content)
        icon_label.setFont(QFont(FONT_FAMILY, 48))
        icon_label.setStyleSheet(f"background: transparent; color: {accent_color};")
        icon_label.setGeometry(0, 0, 64, 64)
        
        # Premium title
        title_label = QLabel(title, content)
        title_label.setFont(QFont(FONT_FAMILY, FONT_SIZE_LARGE + 2, QFont.Weight.DemiBold))
        title_label.setStyleSheet(f"background: transparent; color: {TEXT_PRIMARY};")
        title_label.setGeometry(0, 80, 340, 32)
        
        # Refined description
        desc_label = QLabel(description, content)
        desc_label.setFont(QFont(FONT_FAMILY, FONT_SIZE_NORMAL))
        desc_label.setStyleSheet(f"background: transparent; color: {TEXT_SECONDARY};")
        desc_label.setGeometry(0, 120, 340, 24)
        
        # Transparent to mouse events
        content.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        icon_label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        title_label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        desc_label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        
        card.clicked.connect(lambda: self.tool_selected.emit(tool_id))
        return container
