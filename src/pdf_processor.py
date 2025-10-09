"""
PDF Processor Module

Handles extraction and analysis of scientific PDFs including:
- Text extraction and structure parsing
- Figure and table extraction
- Prediction identification
- Metadata extraction
"""

import pdfplumber
import fitz  # PyMuPDF
import re
from typing import Dict, List, Optional, Any
from pathlib import Path
import logging
from dataclasses import dataclass
from PIL import Image
import io

logger = logging.getLogger(__name__)

@dataclass
class Prediction:
    """Represents a quantitative prediction extracted from a paper"""
    description: str
    value: str
    timeframe: str
    uncertainty: Optional[str] = None
    figure_reference: Optional[str] = None
    data_source: Optional[str] = None

@dataclass
class ExtractedFigure:
    """Represents an extracted figure from a paper"""
    number: str
    caption: str
    image: Image.Image
    page_number: int
    bbox: tuple  # (x0, y0, x1, y1)

@dataclass
class ExtractedTable:
    """Represents an extracted table from a paper"""
    number: str
    caption: str
    data: List[List[str]]
    page_number: int

class PDFProcessor:
    """Main PDF processing class for scientific papers"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
    def analyze_pdf(self, pdf_file) -> Dict[str, Any]:
        """
        Main method to analyze a PDF file
        
        Args:
            pdf_file: Uploaded file object or file path
            
        Returns:
            Dictionary containing extracted paper data
        """
        try:
            # Save uploaded file temporarily if needed
            if hasattr(pdf_file, 'read'):
                temp_path = self._save_uploaded_file(pdf_file)
            else:
                temp_path = pdf_file
            
            # Extract content using multiple methods
            with pdfplumber.open(temp_path) as pdf:
                text_content = self._extract_text(pdf)
                structure = self._parse_structure(text_content)
                figures = self._extract_figures_pdfplumber(pdf)
                tables = self._extract_tables(pdf)
            
            # Use PyMuPDF for better figure extraction
            doc = fitz.open(temp_path)
            figures_mupdf = self._extract_figures_mupdf(doc)
            doc.close()
            
            # Combine and deduplicate figures
            all_figures = self._merge_figures(figures, figures_mupdf)
            
            # Extract predictions
            predictions = self._extract_predictions(text_content, all_figures)
            
            # Extract metadata
            metadata = self._extract_metadata(text_content, temp_path)
            
            # Clean up temp file if created
            if hasattr(pdf_file, 'read') and temp_path.exists():
                temp_path.unlink()
            
            return {
                'text': text_content,
                'structure': structure,
                'figures': all_figures,
                'tables': tables,
                'predictions': predictions,
                'metadata': metadata,
                'file_path': str(temp_path) if not hasattr(pdf_file, 'read') else None
            }
            
        except Exception as e:
            self.logger.error(f"Error analyzing PDF: {e}")
            raise
    
    def _save_uploaded_file(self, uploaded_file) -> Path:
        """Save uploaded file to temporary location"""
        temp_dir = Path("temp")
        temp_dir.mkdir(exist_ok=True)
        
        temp_path = temp_dir / uploaded_file.name
        
        with open(temp_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        return temp_path
    
    def _extract_text(self, pdf) -> str:
        """Extract text content from PDF"""
        text_content = ""
        
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_content += page_text + "\n"
        
        return text_content
    
    def _parse_structure(self, text: str) -> Dict[str, str]:
        """Parse paper structure (title, abstract, sections)"""
        structure = {}
        
        # Extract title (usually first line or after "Title:")
        lines = text.split('\n')
        for i, line in enumerate(lines[:10]):  # Check first 10 lines
            if len(line.strip()) > 10 and not line.strip().startswith(('Abstract', 'Introduction')):
                structure['title'] = line.strip()
                break
        
        # Extract abstract
        abstract_match = re.search(r'Abstract[:\s]*(.*?)(?=Introduction|Keywords|1\.)', 
                                 text, re.DOTALL | re.IGNORECASE)
        if abstract_match:
            structure['abstract'] = abstract_match.group(1).strip()
        
        # Extract sections
        sections = {}
        section_pattern = r'(\d+\.?\s+[A-Z][^.]*?)(?=\d+\.?\s+[A-Z]|$)'
        section_matches = re.findall(section_pattern, text, re.DOTALL)
        
        for i, section in enumerate(section_matches):
            sections[f'section_{i+1}'] = section.strip()
        
        structure['sections'] = sections
        
        return structure
    
    def _extract_figures_pdfplumber(self, pdf) -> List[ExtractedFigure]:
        """Extract figures using pdfplumber"""
        figures = []
        
        for page_num, page in enumerate(pdf.pages):
            # Look for figure images
            images = page.images
            for img in images:
                try:
                    # Extract image
                    img_obj = page.within_bbox(img['bbox']).to_image()
                    pil_image = img_obj.original
                    
                    # Try to find caption
                    caption = self._find_figure_caption(page, img['bbox'])
                    
                    figure = ExtractedFigure(
                        number=f"Figure_{page_num}_{len(figures)}",
                        caption=caption,
                        image=pil_image,
                        page_number=page_num + 1,
                        bbox=img['bbox']
                    )
                    figures.append(figure)
                    
                except Exception as e:
                    self.logger.warning(f"Could not extract figure: {e}")
                    continue
        
        return figures
    
    def _extract_figures_mupdf(self, doc) -> List[ExtractedFigure]:
        """Extract figures using PyMuPDF (better quality)"""
        figures = []
        
        for page_num in range(len(doc)):
            page = doc[page_num]
            
            # Get image list
            image_list = page.get_images()
            
            for img_index, img in enumerate(image_list):
                try:
                    # Get image
                    xref = img[0]
                    pix = fitz.Pixmap(doc, xref)
                    
                    if pix.n - pix.alpha < 4:  # GRAY or RGB
                        img_data = pix.tobytes("png")
                        pil_image = Image.open(io.BytesIO(img_data))
                        
                        # Find caption
                        caption = self._find_figure_caption_mupdf(page)
                        
                        figure = ExtractedFigure(
                            number=f"Figure_{page_num}_{img_index}",
                            caption=caption,
                            image=pil_image,
                            page_number=page_num + 1,
                            bbox=(0, 0, pix.width, pix.height)  # Approximate
                        )
                        figures.append(figure)
                    
                    pix = None
                    
                except Exception as e:
                    self.logger.warning(f"Could not extract figure with PyMuPDF: {e}")
                    continue
        
        return figures
    
    def _extract_tables(self, pdf) -> List[ExtractedTable]:
        """Extract tables from PDF"""
        tables = []
        
        for page_num, page in enumerate(pdf.pages):
            page_tables = page.extract_tables()
            
            for table_index, table in enumerate(page_tables):
                if table:  # Check if table is not empty
                    # Find caption
                    caption = self._find_table_caption(page)
                    
                    extracted_table = ExtractedTable(
                        number=f"Table_{page_num}_{table_index}",
                        caption=caption,
                        data=table,
                        page_number=page_num + 1
                    )
                    tables.append(extracted_table)
        
        return tables
    
    def _find_figure_caption(self, page, bbox) -> str:
        """Find figure caption near the image"""
        # Get text near the image
        text_objects = page.chars
        
        # Look for text containing "Figure" or "Fig"
        for obj in text_objects:
            if 'figure' in obj['text'].lower() or 'fig' in obj['text'].lower():
                # Extract surrounding text
                return obj['text']
        
        return "No caption found"
    
    def _find_figure_caption_mupdf(self, page) -> str:
        """Find figure caption using PyMuPDF"""
        text = page.get_text()
        
        # Look for figure references
        figure_pattern = r'Figure\s+\d+[:\s]*(.*?)(?=\n\n|\n[A-Z]|$)'
        match = re.search(figure_pattern, text, re.IGNORECASE | re.DOTALL)
        
        if match:
            return match.group(1).strip()
        
        return "No caption found"
    
    def _find_table_caption(self, page) -> str:
        """Find table caption"""
        text = page.extract_text()
        
        # Look for table references
        table_pattern = r'Table\s+\d+[:\s]*(.*?)(?=\n\n|\n[A-Z]|$)'
        match = re.search(table_pattern, text, re.IGNORECASE | re.DOTALL)
        
        if match:
            return match.group(1).strip()
        
        return "No caption found"
    
    def _extract_predictions(self, text: str, figures: List[ExtractedFigure]) -> List[Prediction]:
        """Extract quantitative predictions from text and figures"""
        predictions = []
        
        # Patterns for common prediction formats
        prediction_patterns = [
            r'will\s+(?:reach|be|increase|decrease|change)\s+to\s+([0-9.,]+)\s*([a-zA-Z%°C]+)',
            r'projected?\s+(?:to\s+)?(?:reach|be|increase|decrease|change)\s+(?:to\s+)?([0-9.,]+)\s*([a-zA-Z%°C]+)',
            r'expected?\s+(?:to\s+)?(?:reach|be|increase|decrease|change)\s+(?:to\s+)?([0-9.,]+)\s*([a-zA-Z%°C]+)',
            r'forecast\s+(?:to\s+)?(?:reach|be|increase|decrease|change)\s+(?:to\s+)?([0-9.,]+)\s*([a-zA-Z%°C]+)'
        ]
        
        # Look for timeframes
        timeframe_patterns = [
            r'by\s+(\d{4})',
            r'in\s+(\d+)\s+years?',
            r'within\s+(\d+)\s+years?',
            r'over\s+the\s+next\s+(\d+)\s+years?'
        ]
        
        for pattern in prediction_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            
            for match in matches:
                value = match.group(1)
                unit = match.group(2)
                
                # Find timeframe
                timeframe = "Unknown"
                for tf_pattern in timeframe_patterns:
                    tf_match = re.search(tf_pattern, text[max(0, match.start()-200):match.end()+200], re.IGNORECASE)
                    if tf_match:
                        timeframe = tf_match.group(1)
                        break
                
                # Get context
                start = max(0, match.start() - 100)
                end = min(len(text), match.end() + 100)
                context = text[start:end]
                
                prediction = Prediction(
                    description=context.strip(),
                    value=f"{value} {unit}",
                    timeframe=timeframe,
                    figure_reference=None  # TODO: Link to figures
                )
                predictions.append(prediction)
        
        return predictions
    
    def _extract_metadata(self, text: str, file_path: Path) -> Dict[str, Any]:
        """Extract paper metadata"""
        metadata = {
            'file_name': file_path.name if file_path else 'Unknown',
            'file_size': file_path.stat().st_size if file_path and file_path.exists() else 0,
            'word_count': len(text.split()),
            'page_count': 0,  # TODO: Extract from PDF
            'publication_year': None,
            'authors': [],
            'doi': None,
            'keywords': []
        }
        
        # Extract publication year
        year_match = re.search(r'\b(19|20)\d{2}\b', text)
        if year_match:
            metadata['publication_year'] = int(year_match.group())
        
        # Extract DOI
        doi_match = re.search(r'10\.\d+/[^\s]+', text)
        if doi_match:
            metadata['doi'] = doi_match.group()
        
        # Extract authors (simple pattern)
        author_pattern = r'([A-Z][a-z]+\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)'
        authors = re.findall(author_pattern, text[:1000])  # First 1000 chars
        metadata['authors'] = list(set(authors))[:10]  # Limit to 10 unique authors
        
        return metadata
    
    def _merge_figures(self, figures1: List[ExtractedFigure], figures2: List[ExtractedFigure]) -> List[ExtractedFigure]:
        """Merge and deduplicate figures from different extraction methods"""
        # Simple merge - in practice, you'd want more sophisticated deduplication
        all_figures = figures1 + figures2
        
        # Remove duplicates based on page number and rough position
        unique_figures = []
        seen = set()
        
        for figure in all_figures:
            key = (figure.page_number, figure.bbox[0] // 100, figure.bbox[1] // 100)
            if key not in seen:
                seen.add(key)
                unique_figures.append(figure)
        
        return unique_figures
