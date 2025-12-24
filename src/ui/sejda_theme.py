"""
Luxury Light Theme - Premium, sophisticated design with perfect visibility
"""

# ============= LUXURY COLOR PALETTE =============
# Sophisticated neutral backgrounds
BG_PEARL = "#fafbfc"          # Main background - soft pearl white
BG_IVORY = "#ffffff"          # Cards and panels - pure ivory
BG_WHITE = "#ffffff"          # Alias for BG_IVORY (backward compatibility)
BG_CHAMPAGNE = "#f8f8f6"      # Subtle variation - champagne
BG_CANVAS = "#f5f5f5"         # Canvas areas

# Premium accent - sophisticated gold/bronze
ACCENT_GOLD = "#c9a961"       # Primary gold
ACCENT_GOLD_LIGHT = "#d4b976" # Light gold for hovers
ACCENT_GOLD_DARK = "#b89850"  # Dark gold for active states

# Tool card accents - vibrant but elegant
ACCENT_CORAL = "#ff7675"      # Edit PDF
ACCENT_MINT = "#55efc4"       # Merge PDFs  
ACCENT_AMBER = "#fdcb6e"      # Images to PDF
ACCENT_LAVENDER = "#a29bfe"   # Unlock PDF

# Text colors - high contrast for readability
TEXT_PRIMARY = "#2d3436"      # Almost black for main text
TEXT_SECONDARY = "#636e72"    # Medium gray for secondary text
TEXT_TERTIARY = "#95a5a6"     # Light gray for hints
TEXT_WHITE = "#ffffff"        # White for dark backgrounds

# Borders - subtle and elegant
BORDER_LIGHT = "#e9ecef"      # Very light borders
BORDER_MEDIUM = "#dee2e6"     # Medium borders
BORDER_GOLD = "#c9a961"       # Gold accent borders

# Shadows - soft and luxurious
SHADOW_SOFT = "rgba(0, 0, 0, 0.06)"
SHADOW_MEDIUM = "rgba(0, 0, 0, 0.12)"

# ============= SPACING & DIMENSIONS =============
SPACING_TINY = 4
SPACING_SMALL = 8
SPACING_MEDIUM = 16
SPACING_LARGE = 24
SPACING_XLARGE = 32
SPACING_XXLARGE = 48

BORDER_RADIUS = 12
BORDER_RADIUS_LARGE = 16
BUTTON_HEIGHT = 40
TOOLBAR_HEIGHT = 64
ACTIONS_BAR_HEIGHT = 72

# ============= TYPOGRAPHY =============
FONT_FAMILY = "Segoe UI"
FONT_SIZE_SMALL = 13
FONT_SIZE_NORMAL = 14
FONT_SIZE_MEDIUM = 16
FONT_SIZE_LARGE = 18
FONT_SIZE_XLARGE = 24
FONT_SIZE_HEADER = 36

# ============= ANNOTATION COLORS (RGB for PyMuPDF) =============
HIGHLIGHT_YELLOW = (1, 1, 0)
HIGHLIGHT_RED = (1, 0, 0)
HIGHLIGHT_BLUE = (0, 0, 1)
HIGHLIGHT_GREEN = (0, 1, 0)

# ============= STYLING FUNCTIONS =============

def get_gradient_background():
    """Premium gradient background"""
    return f"background-color: {BG_PEARL};"

def get_header_title_style():
    """Elegant header styling"""
    return f"""
        color: {TEXT_PRIMARY};
        font-size: {FONT_SIZE_HEADER}px;
        font-weight: 600;
        letter-spacing: -0.5px;
        background: transparent;
    """

def get_subtitle_style():
    """Sophisticated subtitle styling"""
    return f"""
        color: {TEXT_SECONDARY};
        font-size: {FONT_SIZE_MEDIUM}px;
        font-weight: 400;
        background: transparent;
    """

# ============= BUTTON STYLES =============
BUTTON_PRIMARY_STYLE = f"""
    QPushButton {{
        background-color: {ACCENT_GOLD};
        color: {TEXT_WHITE};
        border: none;
        border-radius: {BORDER_RADIUS}px;
        padding: 12px 24px;
        font-size: {FONT_SIZE_NORMAL}px;
        font-weight: 500;
    }}
    QPushButton:hover {{
        background-color: {ACCENT_GOLD_LIGHT};
    }}
    QPushButton:pressed {{
        background-color: {ACCENT_GOLD_DARK};
    }}
"""

BUTTON_SECONDARY_STYLE = f"""
    QPushButton {{
        background-color: {BG_IVORY};
        color: {TEXT_PRIMARY};
        border: 1.5px solid {BORDER_MEDIUM};
        border-radius: {BORDER_RADIUS}px;
        padding: 12px 24px;
        font-size: {FONT_SIZE_NORMAL}px;
        font-weight: 500;
    }}
    QPushButton:hover {{
        border-color: {ACCENT_GOLD};
        background-color: {BG_CHAMPAGNE};
    }}
    QPushButton:pressed {{
        background-color: {BORDER_LIGHT};
    }}
"""

# ============= COMPONENT STYLES =============
TOOLBAR_STYLE = f"""
QToolBar {{
    background-color: {BG_IVORY};
    border-bottom: 1px solid {BORDER_LIGHT};
    spacing: {SPACING_SMALL}px;
    padding: {SPACING_SMALL}px {SPACING_MEDIUM}px;
}}
QToolButton {{
    background-color: transparent;
    color: {TEXT_PRIMARY};
    border: 1px solid {BORDER_LIGHT};
    border-radius: {SPACING_SMALL}px;
    padding: {SPACING_SMALL}px {SPACING_MEDIUM}px;
    font-size: {FONT_SIZE_NORMAL}px;
}}
QToolButton:hover {{
    background-color: {BG_CHAMPAGNE};
    border-color: {ACCENT_GOLD};
}}
QToolButton:checked {{
    background-color: {ACCENT_GOLD};
    color: {TEXT_WHITE};
    border-color: {ACCENT_GOLD};
}}
"""

ACTIONS_BAR_STYLE = f"""
QWidget {{
    background-color: {BG_IVORY};
    border-top: 1px solid {BORDER_LIGHT};
    padding: {SPACING_MEDIUM}px {SPACING_LARGE}px;
}}
"""

def get_list_style():
    """Elegant list widget styling"""
    return f"""
        QListWidget {{
            background-color: {BG_IVORY};
            border: 1.5px solid {BORDER_LIGHT};
            border-radius: {BORDER_RADIUS}px;
            padding: {SPACING_MEDIUM}px;
            color: {TEXT_PRIMARY};
            font-size: {FONT_SIZE_NORMAL}px;
        }}
        QListWidget::item {{
            padding: {SPACING_SMALL}px;
            border-radius: {SPACING_SMALL}px;
        }}
        QListWidget::item:hover {{
            background-color: {BG_CHAMPAGNE};
        }}
        QListWidget::item:selected {{
            background-color: {ACCENT_GOLD};
            color: {TEXT_WHITE};
        }}
    """
