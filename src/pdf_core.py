import fitz  # PyMuPDF
from PySide6.QtGui import QImage, QPixmap

class PDFDocument:
    def __init__(self):
        self.doc = None
        self.path = None

    def load(self, path):
        if self.doc:
            self.doc.close()
        self.doc = fitz.open(path)
        self.path = path

    def load_from_bytes(self, data):
        if self.doc:
            self.doc.close()
        # Open from bytes, specify filetype as "pdf"
        self.doc = fitz.open("pdf", data)
        # Keep the original path for saving later (if desired) or treat as modified

    def get_bytes(self):
        if not self.doc:
            return None
        # Return PDF as bytes
        return self.doc.tobytes()

    def page_count(self):
        if not self.doc:
            return 0
        return len(self.doc)

    def get_page_pixmap(self, page_index, scale=1.0):
        if not self.doc:
            return None
        # ... logic handles index check internally via try or check len ...
        if not (0 <= page_index < len(self.doc)):
            return None
        
        page = self.doc.load_page(page_index)
        mat = fitz.Matrix(scale, scale)
        pix = page.get_pixmap(matrix=mat)
        
        # Convert fitz pixmap to QPixmap
        img_format = QImage.Format.Format_RGB888
        image = QImage(pix.samples, pix.width, pix.height, pix.stride, img_format)
        
        # Copy to decouple from fitz memory
        return QPixmap.fromImage(image.copy())

    def close(self):
        if self.doc:
            self.doc.close()
            self.doc = None

    def apply_redactions(self, redactions):
        """
        redactions: list of tuples (page_index, rect)
        rect is (x0, y0, x1, y1) in PDF coordinates
        """
        if not self.doc:
            return

        for page_index, rect in redactions:
            if not (0 <= page_index < len(self.doc)):
                continue
            
            page = self.doc[page_index]
            # PyMuPDF Rect
            fitz_rect = fitz.Rect(rect)
            
            # Add redaction annotation
            page.add_redact_annot(fitz_rect, fill=(0, 0, 0))
            
            # Apply redactions (removes text/images under rect)
            page.apply_redactions()

    def insert_text(self, page_index, point, text, fontsize=11, color=(0, 0, 0)):
        """
        point: (x, y) in PDF coordinates
        """
        if not self.doc:
            return
        
        if not (0 <= page_index < len(self.doc)):
            return

        page = self.doc[page_index]
        # insert_text expects Point(x, y)
        page.insert_text(point, text, fontsize=fontsize, color=color)

    def apply_highlights(self, highlights, color="yellow"):
        """
        highlights: list of tuples (page_index, rect)
        color: highlight color - "yellow", "red", "blue", or "green"
        """
        if not self.doc:
            return
        
        # Map color names to RGB values (normalized 0-1)
        color_map = {
            "yellow": (1, 1, 0),
            "red": (1, 0, 0),
            "blue": (0, 0, 1),
            "green": (0, 1, 0)
        }
        rgb_color = color_map.get(color, (1, 1, 0))  # default yellow

        for page_index, rect in highlights:
            if not (0 <= page_index < len(self.doc)):
                continue
            
            page = self.doc[page_index]
            fitz_rect = fitz.Rect(rect)
            
            # Remove any existing annotations in this area first
            for annot in page.annots():
                if annot.type[0] == 8:  # 8 is highlight annotation
                    annot_rect = annot.rect
                    # Check if annotations overlap
                    if fitz_rect.intersects(annot_rect):
                        page.delete_annot(annot)
            
            # Add new highlight with selected color
            annot = page.add_highlight_annot(fitz_rect)
            # Set the color
            annot.set_colors(stroke=rgb_color)
            annot.update()
    
    def apply_strikeouts(self, strikeouts):
        """
        strikeouts: list of tuples (page_index, rect)
        Apply strikeout annotations (line through text)
        """
        if not self.doc:
            return

        for page_index, rect in strikeouts:
            if not (0 <= page_index < len(self.doc)):
                continue
            
            page = self.doc[page_index]
            fitz_rect = fitz.Rect(rect)
            annot = page.add_strikeout_annot(fitz_rect)
            annot.update()
    
    def apply_underlines(self, underlines):
        """
        underlines: list of tuples (page_index, rect)
        Apply underline annotations
        """
        if not self.doc:
            return

        for page_index, rect in underlines:
            if not (0 <= page_index < len(self.doc)):
                continue
            
            page = self.doc[page_index]
            fitz_rect = fitz.Rect(rect)
            annot = page.add_underline_annot(fitz_rect)
            annot.update()
    
    def apply_whiteouts(self, whiteouts):
        """
        whiteouts: list of tuples (page_index, rect)
        Apply white-fill redactions (cover content with white)
        """
        if not self.doc:
            return

        for page_index, rect in whiteouts:
            if not (0 <= page_index < len(self.doc)):
                continue
            
            page = self.doc[page_index]
            fitz_rect = fitz.Rect(rect)
            # White fill redaction
            page.add_redact_annot(fitz_rect, fill=(1, 1, 1))
            page.apply_redactions()
    
    def get_text_objects(self, page_index):
        """
        Returns a list of LINE objects:
        [{
            'bbox': (x0, y0, x1, y1), 
            'text': str, 
            'origin': (x, y),
            'spans': [ ... span info ... ]
        }]
        """
        if not self.doc: return []
        if not (0 <= page_index < len(self.doc)): return []

        page = self.doc[page_index]
        blocks = page.get_text("dict")["blocks"]
        lines = []
        
        for b in blocks:
            if b['type'] == 0: # text block
                for line in b['lines']:
                    # Aggregate line text and bbox
                    line_text = "".join([span['text'] for span in line['spans']])
                    line_bbox = line['bbox']
                    # Use the origin of the first span (usually baseline start)
                    # Or 'dir' vector + origin? Dict gives 'bbox' for line but not direct origin key sometimes?
                    # line['spans'][0]['origin'] is reliable for the start.
                    if not line['spans']: continue
                    
                    line_origin = line['spans'][0]['origin']
                    
                    # Store style from first span as "dominant" style for the line (simplification)
                    first_span = line['spans'][0]
                    style = {
                        'size': first_span['size'],
                        'font': first_span['font'],
                        'color': first_span['color']
                    }

                    lines.append({
                        'bbox': line_bbox,
                        'text': line_text,
                        'origin': line_origin,
                        'size': style['size'],
                        'font': style['font'],
                        'color': style['color'],
                        'spans': line['spans'] # Keep detailed span info if needed
                    })
        return lines

    def edit_text_line(self, page_index, line_obj, new_text):
        if not self.doc: return
        if not (0 <= page_index < len(self.doc)): return

        page = self.doc[page_index]
        
        # Safe Redaction to prevent eating next line
        # Shrink the bbox slightly relative to its center or just top/bottom
        l_bbox = line_obj['bbox']
        # x0, y0, x1, y1
        # Reduce height by small factor to avoid descender/ascender overlap from neighbors
        # especially if redaction is "greedy"
        
        # However, if we don't redact enough, we leave artifacts.
        # Better strategy: strict intersection?
        # Let's try shrinking the REDACTION rect by 1px on top and bottom valid coordinates?
        # Coordinates are floats. 0.5 points?
        safe_margin = 1.0 # 1 point margin
        rect = fitz.Rect(l_bbox)
        
        # Only shrink if height > 2 * margin
        if rect.height > 2 * safe_margin:
            rect.y0 += safe_margin
            rect.y1 -= safe_margin
            
        # Also, sometimes the bbox provided by PyMuPDF is exactly tight to glyphs.
        # If we shrink, we might miss parts of the specific line we WANT to delete.
        # The user's issue "replaces next line also" implies the bbox was TOO BIG.
        # Line bboxes in PyMuPDF usually encompass the line height.
        # An alternative is to use text redaction (search for text?) NO, that fails with duplicates.
        # Let's trust the shrink strategy for now.
        
        page.add_redact_annot(rect, fill=(1, 1, 1)) # White fill
        page.apply_redactions()
        
        # Font/Color logic
        fontname = "helv"
        original_font = line_obj['font'].lower()
        if "times" in original_font: fontname = "ti"
        elif "courier" in original_font: fontname = "cour"
        elif "symbol" in original_font: fontname = "sym"
        
        c = line_obj['color']
        r = ((c >> 16) & 0xFF) / 255.0
        g = ((c >> 8) & 0xFF) / 255.0
        b = (c & 0xFF) / 255.0
        
        page.insert_text(line_obj['origin'], new_text, fontsize=line_obj['size'], fontname=fontname, color=(r, g, b))

    def save(self, path):
        if self.doc:
            self.doc.save(path)
