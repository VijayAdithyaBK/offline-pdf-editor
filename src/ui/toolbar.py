"""
Horizontal toolbar for Sejda-style PDF editor.
Contains organized tool groups: Text, Annotate, Whiteout, Shapes, Images, etc.
"""

from PySide6.QtWidgets import (QToolBar, QToolButton, QMenu, QWidget, 
                                QHBoxLayout, QLabel, QComboBox, QColorDialog,
                                QWidgetAction, QSpinBox, QSizePolicy, QPushButton)
from PySide6.QtGui import QIcon, QColor, QAction
from PySide6.QtCore import Qt, Signal
from src.ui.sejda_theme import *

class FontPicker(QComboBox):
    """Dropdown for selecting font family."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.addItems([
            "Arial",
            "Helvetica", 
            "Times New Roman",
            "Courier New",
            "Verdana",
            "Georgia",
            "Comic Sans MS"
        ])
        self.setMinimumWidth(150)

class FontSizePicker(QSpinBox):
    """Spinner for selecting font size."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setRange(8, 72)
        self.setValue(12)
        self.setSuffix(" pt")
        self.setMaximumWidth(80)

class ColorButton(QToolButton):
    """Button with color indicator for picking colors."""
    colorChanged = Signal(QColor)
    
    def __init__(self, initial_color=Qt.GlobalColor.black, parent=None):
        super().__init__(parent)
        self.current_color = QColor(initial_color)
        self.setText("Color")
        self.clicked.connect(self.pick_color)
        self.update_icon()
    
    def update_icon(self):
        # Simple color indicator in button text
        self.setStyleSheet(f"""
            QToolButton {{
                background-color: {self.current_color.name()};
                color: {'white' if self.current_color.lightness() < 128 else 'black'};
                border: 1px solid {BORDER_MEDIUM};
                border-radius: 4px;
                padding: 6px 12px;
            }}
        """)
    
    def pick_color(self):
        color = QColorDialog.getColor(self.current_color, self)
        if color.isValid():
            self.current_color = color
            self.update_icon()
            self.colorChanged.emit(color)

class SejdaToolbar(QToolBar):
    """Main horizontal toolbar with all editing tools."""
    
    # Tool activation signals
    tool_activated = Signal(str)  # tool name
    text_properties_changed = Signal(dict)  # {font, size, color}
    annotation_selected = Signal(str, str)  # (type, color)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMovable(False)
        self.setFixedHeight(TOOLBAR_HEIGHT)
        self.setStyleSheet(TOOLBAR_STYLE)
        
        self.active_tool = None
        
        self._setup_tools()
    
    def _setup_tools(self):
        """Create all tool buttons and groups."""
        
        # Home button (first item)
        home_btn = QPushButton("🏠 Home")
        home_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {BG_WHITE};
                border: 1px solid {BORDER_MEDIUM};
                border-radius: 4px;
                padding: 6px 12px;
                font-size: {FONT_SIZE_NORMAL}px;
                color: {TEXT_PRIMARY};
            }}
            QPushButton:hover {{
                background-color: {BG_CANVAS};
                border: 1px solid {ACCENT_GOLD};
            }}
        """)
        home_btn.clicked.connect(lambda: self.tool_activated.emit("HOME"))
        self.addWidget(home_btn)
        
        self.addSeparator()
        
        # Text Tools Section
        self._add_separator_label("Text")
        
        self.text_tool_btn = self._create_tool_button("Add Text", "TEXT")
        self.addWidget(self.text_tool_btn)
        
        # Font controls (shown when text tool active)
        self.font_picker = FontPicker(self)
        self.font_picker.currentTextChanged.connect(self._on_text_property_changed)
        self.addWidget(self.font_picker)
        
        self.font_size = FontSizePicker(self)
        self.font_size.valueChanged.connect(self._on_text_property_changed)
        self.addWidget(self.font_size)
        
        self.text_color_btn = ColorButton(Qt.GlobalColor.black, self)
        self.text_color_btn.colorChanged.connect(self._on_text_property_changed)
        self.addWidget(self.text_color_btn)
        
        self.addSeparator()
        
        # Annotate Tools Section
        self._add_separator_label("Annotate")
        
        annotate_menu = QMenu(self)
        
        # Highlight submenu
        highlight_menu = QMenu("Highlight", self)
        for color_name, color_hex in [
            ("Yellow", HIGHLIGHT_YELLOW),
            ("Red", HIGHLIGHT_RED),
            ("Blue", HIGHLIGHT_BLUE),
            ("Green", HIGHLIGHT_GREEN)
        ]:
            action = QAction(color_name, self)
            action.triggered.connect(
                lambda checked, c=color_name.lower(): self.annotation_selected.emit("highlight", c)
            )
            highlight_menu.addAction(action)
        
        annotate_menu.addMenu(highlight_menu)
        
        # Strikeout
        strikeout_action = QAction("Strikeout", self)
        strikeout_action.triggered.connect(
            lambda: self.annotation_selected.emit("strikeout", "default")
        )
        annotate_menu.addAction(strikeout_action)
        
        # Underline
        underline_action = QAction("Underline", self)
        underline_action.triggered.connect(
            lambda: self.annotation_selected.emit("underline", "default")
        )
        annotate_menu.addAction(underline_action)
        
        annotate_btn = QToolButton(self)
        annotate_btn.setText("Annotate ▼")
        annotate_btn.setMenu(annotate_menu)
        annotate_btn.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        self.addWidget(annotate_btn)
        
        self.addSeparator()
        
        # Whiteout/Redact Section
        self._add_separator_label("Redact")
        
        self.whiteout_btn = self._create_tool_button("Whiteout", "WHITEOUT")
        self.addWidget(self.whiteout_btn)
        
        self.redact_btn = self._create_tool_button("Redact", "REDACT")
        self.addWidget(self.redact_btn)
        
        
        self.addSeparator()
        
        # Spacer to push remaining items to the right
        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.addWidget(spacer)
        
        # Zoom controls
        self._add_separator_label("Zoom")
        
        zoom_out_btn = QToolButton(self)
        zoom_out_btn.setText("−")
        zoom_out_btn.clicked.connect(lambda: self.tool_activated.emit("ZOOM_OUT"))
        self.addWidget(zoom_out_btn)
        
        zoom_reset_btn = QToolButton(self)
        zoom_reset_btn.setText("100%")
        zoom_reset_btn.clicked.connect(lambda: self.tool_activated.emit("ZOOM_RESET"))
        self.addWidget(zoom_reset_btn)
        
        zoom_in_btn = QToolButton(self)
        zoom_in_btn.setText("+")
        zoom_in_btn.clicked.connect(lambda: self.tool_activated.emit("ZOOM_IN"))
        self.addWidget(zoom_in_btn)
    
    def _create_tool_button(self, text, tool_name):
        """Create a checkable tool button."""
        btn = QToolButton(self)
        btn.setText(text)
        btn.setCheckable(True)
        btn.clicked.connect(lambda: self._activate_tool(tool_name))
        return btn
    
    def _add_separator_label(self, text):
        """Add a labeled separator."""
        label = QLabel(text)
        label.setStyleSheet(f"color: {TEXT_SECONDARY}; font-size: {FONT_SIZE_SMALL}px; padding: 0 10px;")
        self.addWidget(label)
    
    def _activate_tool(self, tool_name):
        """Activate a specific tool and deactivate others."""
        # Deactivate all tool buttons
        for btn in [self.text_tool_btn, self.whiteout_btn, self.redact_btn]:
            btn.setChecked(False)
        
        # Activate the selected tool
        self.active_tool = tool_name
        
        # Check the appropriate button
        if tool_name == "TEXT":
            self.text_tool_btn.setChecked(True)
        elif tool_name == "WHITEOUT":
            self.whiteout_btn.setChecked(True)
        elif tool_name == "REDACT":
            self.redact_btn.setChecked(True)
        
        self.tool_activated.emit(tool_name)
    
    def _on_text_property_changed(self):
        """Emit text properties when any text control changes."""
        properties = {
            'font': self.font_picker.currentText(),
            'size': self.font_size.value(),
            'color': self.text_color_btn.current_color
        }
        self.text_properties_changed.emit(properties)
