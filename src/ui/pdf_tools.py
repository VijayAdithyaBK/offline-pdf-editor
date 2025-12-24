"""
PDF Tools: Merge, Convert, Unlock implementations.
"""

import fitz
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                                QPushButton, QListWidget, QFileDialog, 
                                QMessageBox, QInputDialog, QLineEdit)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from src.ui.sejda_theme import *

class MergePDFWidget(QWidget):
    """Widget for merging multiple PDFs."""
    
    home_clicked = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()
        self.pdf_files = []
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(SPACING_XXLARGE, SPACING_XXLARGE, SPACING_XXLARGE, SPACING_XXLARGE)
        layout.setSpacing(SPACING_LARGE)
        
        self.setStyleSheet(get_gradient_background())
        
        # Title
        title = QLabel("Merge PDF Files")
        title.setFont(QFont(FONT_FAMILY, FONT_SIZE_HEADER, QFont.Weight.DemiBold))
        title.setStyleSheet(get_header_title_style())
        layout.addWidget(title)
        
        # File list
        self.file_list = QListWidget()
        self.file_list.setStyleSheet(get_list_style())
        self.file_list.setStyleSheet(f"""
            QListWidget {{
                background-color: {BG_WHITE};
                border: 1px solid {BORDER_LIGHT};
                border-radius: {BORDER_RADIUS}px;
                padding: {SPACING_SMALL}px;
            }}
        """)
        layout.addWidget(self.file_list)
        
        # Buttons
        btn_layout = QHBoxLayout()
        
        home_btn = QPushButton("🏠 Home")
        home_btn.setStyleSheet(BUTTON_SECONDARY_STYLE)
        home_btn.clicked.connect(self.home_clicked.emit)
        btn_layout.addWidget(home_btn)
        
        btn_layout.addStretch()
        
        add_btn = QPushButton("Add PDF Files")
        add_btn.setStyleSheet(BUTTON_SECONDARY_STYLE)
        add_btn.clicked.connect(self.add_files)
        btn_layout.addWidget(add_btn)
        
        remove_btn = QPushButton("Remove Selected")
        remove_btn.setStyleSheet(BUTTON_SECONDARY_STYLE)
        remove_btn.clicked.connect(self.remove_selected)
        btn_layout.addWidget(remove_btn)
        
        merge_btn = QPushButton("Merge PDFs")
        merge_btn.setStyleSheet(BUTTON_PRIMARY_STYLE)
        merge_btn.clicked.connect(self.merge_pdfs)
        btn_layout.addWidget(merge_btn)
        
        layout.addLayout(btn_layout)
    
    def add_files(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, "Select PDF Files", "", "PDF Files (*.pdf)"
        )
        if files:
            self.pdf_files.extend(files)
            for f in files:
                self.file_list.addItem(f)
    
    def remove_selected(self):
        for item in self.file_list.selectedItems():
            idx = self.file_list.row(item)
            self.file_list.takeItem(idx)
            del self.pdf_files[idx]
    
    def merge_pdfs(self):
        if len(self.pdf_files) < 2:
            QMessageBox.warning(self, "Error", "Please select at least 2 PDF files to merge.")
            return
        
        output_path, _ = QFileDialog.getSaveFileName(
            self, "Save Merged PDF", "", "PDF Files (*.pdf)"
        )
        
        if not output_path:
            return
        
        try:
            merged_doc = fitz.open()
            for pdf_path in self.pdf_files:
                doc = fitz.open(pdf_path)
                merged_doc.insert_pdf(doc)
                doc.close()
            
            merged_doc.save(output_path)
            merged_doc.close()
            
            QMessageBox.information(self, "Success", f"PDFs merged successfully!\nSaved to: {output_path}")
            
            # Clear list
            self.pdf_files = []
            self.file_list.clear()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to merge PDFs:\n{str(e)}")

class ConvertImagesPDFWidget(QWidget):
    """Widget for converting images to PDF."""
    
    home_clicked = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()
        self.image_files = []
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(SPACING_XXLARGE, SPACING_XXLARGE, SPACING_XXLARGE, SPACING_XXLARGE)
        layout.setSpacing(SPACING_LARGE)
        
        self.setStyleSheet(get_gradient_background())
        
        # Title
        title = QLabel("Convert Images to PDF")
        title.setFont(QFont(FONT_FAMILY, FONT_SIZE_HEADER, QFont.Weight.DemiBold))
        title.setStyleSheet(get_header_title_style())
        layout.addWidget(title)
        
        # File list
        self.file_list = QListWidget()
        self.file_list.setStyleSheet(get_list_style())
        self.file_list.setStyleSheet(f"""
            QListWidget {{
                background-color: {BG_WHITE};
                border: 1px solid {BORDER_LIGHT};
                border-radius: {BORDER_RADIUS}px;
                padding: {SPACING_SMALL}px;
            }}
        """)
        layout.addWidget(self.file_list)
        
        # Buttons
        btn_layout = QHBoxLayout()
        
        home_btn = QPushButton("🏠 Home")
        home_btn.setStyleSheet(BUTTON_SECONDARY_STYLE)
        home_btn.clicked.connect(self.home_clicked.emit)
        btn_layout.addWidget(home_btn)
        
        btn_layout.addStretch()
        
        add_btn = QPushButton("Add Images")
        add_btn.setStyleSheet(BUTTON_SECONDARY_STYLE)
        add_btn.clicked.connect(self.add_images)
        btn_layout.addWidget(add_btn)
        
        remove_btn = QPushButton("Remove Selected")
        remove_btn.setStyleSheet(BUTTON_SECONDARY_STYLE)
        remove_btn.clicked.connect(self.remove_selected)
        btn_layout.addWidget(remove_btn)
        
        convert_btn = QPushButton("Convert to PDF")
        convert_btn.setStyleSheet(BUTTON_PRIMARY_STYLE)
        convert_btn.clicked.connect(self.convert_to_pdf)
        btn_layout.addWidget(convert_btn)
        
        layout.addLayout(btn_layout)
    
    def add_images(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, "Select Image Files", "", 
            "Image Files (*.png *.jpg *.jpeg *.bmp *.tiff)"
        )
        if files:
            self.image_files.extend(files)
            for f in files:
                self.file_list.addItem(f)
    
    def remove_selected(self):
        for item in self.file_list.selectedItems():
            idx = self.file_list.row(item)
            self.file_list.takeItem(idx)
            del self.image_files[idx]
    
    def convert_to_pdf(self):
        if not self.image_files:
            QMessageBox.warning(self, "Error", "Please select at least 1 image file.")
            return
        
        output_path, _ = QFileDialog.getSaveFileName(
            self, "Save PDF", "", "PDF Files (*.pdf)"
        )
        
        if not output_path:
            return
        
        try:
            doc = fitz.open()
            for img_path in self.image_files:
                img_doc = fitz.open(img_path)
                pdf_bytes = img_doc.convert_to_pdf()
                img_pdf = fitz.open("pdf", pdf_bytes)
                doc.insert_pdf(img_pdf)
                img_pdf.close()
                img_doc.close()
            
            doc.save(output_path)
            doc.close()
            
            QMessageBox.information(self, "Success", f"PDF created successfully!\nSaved to: {output_path}")
            
            # Clear list
            self.image_files = []
            self.file_list.clear()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to convert images:\n{str(e)}")

class UnlockPDFWidget(QWidget):
    """Widget for unlocking password-protected PDFs."""
    
    home_clicked = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(SPACING_XXLARGE, SPACING_XXLARGE, SPACING_XXLARGE, SPACING_XXLARGE)
        layout.setSpacing(SPACING_LARGE)
        
        self.setStyleSheet(get_gradient_background())
        
        # Title
        title = QLabel("Unlock PDF")
        title.setFont(QFont(FONT_FAMILY, FONT_SIZE_HEADER, QFont.Weight.DemiBold))
        title.setStyleSheet(get_header_title_style())
        layout.addWidget(title)
        
        # Instructions
        inst = QLabel("Select a password-protected PDF file to unlock.")
        inst.setFont(QFont(FONT_FAMILY, FONT_SIZE_MEDIUM))
        inst.setStyleSheet(get_subtitle_style())
        layout.addWidget(inst)
        
        layout.addStretch()
        
        # Buttons
        btn_layout = QHBoxLayout()
        
        home_btn = QPushButton("🏠 Home")
        home_btn.setStyleSheet(BUTTON_SECONDARY_STYLE)
        home_btn.clicked.connect(self.home_clicked.emit)
        btn_layout.addWidget(home_btn)
        
        btn_layout.addStretch()
        
        select_btn = QPushButton("Select PDF File")
        select_btn.setStyleSheet(BUTTON_PRIMARY_STYLE)
        select_btn.clicked.connect(self.unlock_pdf)
        btn_layout.addWidget(select_btn)
        
        layout.addLayout(btn_layout)
    
    def unlock_pdf(self):
        pdf_path, _ = QFileDialog.getOpenFileName(
            self, "Select PDF File", "", "PDF Files (*.pdf)"
        )
        
        if not pdf_path:
            return
        
        try:
            doc = fitz.open(pdf_path)
            
            if not doc.is_encrypted:
                QMessageBox.information(self, "Info", "This PDF is not password-protected.")
                doc.close()
                return
            
            # Ask for password
            password, ok = QInputDialog.getText(
                self, "Enter Password", "PDF Password:", 
                QLineEdit.EchoMode.Password
            )
            
            if not ok:
                doc.close()
                return
            
            # Try to unlock
            if not doc.authenticate(password):
                QMessageBox.warning(self, "Error", "Incorrect password!")
                doc.close()
                return
            
            # Save unlocked version
            output_path, _ = QFileDialog.getSaveFileName(
                self, "Save Unlocked PDF", "", "PDF Files (*.pdf)"
            )
            
            if not output_path:
                doc.close()
                return
            
            doc.save(output_path, encryption=fitz.PDF_ENCRYPT_NONE)
            doc.close()
            
            QMessageBox.information(self, "Success", f"PDF unlocked successfully!\nSaved to: {output_path}")
        
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to unlock PDF:\n{str(e)}")
