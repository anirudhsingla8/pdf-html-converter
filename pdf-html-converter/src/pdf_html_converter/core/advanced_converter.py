"""Advanced converter with additional features"""
import fitz
from bs4 import BeautifulSoup
from typing import Dict, Any

from .converter import PDFHTMLConverter
from ..utils.logger import setup_logger
from ..config.settings import QUALITY_PRESETS

logger = setup_logger(__name__)

class AdvancedPDFHTMLConverter(PDFHTMLConverter):
    """Extended converter with advanced features"""
    
    def pdf_to_html_with_analysis(self, pdf_path: str, output_path: str) -> Dict[str, Any]:
        """Enhanced PDF to HTML with document analysis"""
        try:
            doc = fitz.open(pdf_path)
            
            result = {
                'success': True,
                'pages': [],
                'metadata': doc.metadata,
                'page_count': len(doc),
                'text_content': [],
                'document_info': {}
            }
            
            total_words = 0
            total_images = 0
            
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                
                # Extract structured text
                text_dict = page.get_text("dict")
                blocks = text_dict["blocks"]
                page_text = page.get_text()
                word_count = len(page_text.split())
                image_count = len(page.get_images())
                
                page_info = {
                    'page_number': page_num + 1,
                    'word_count': word_count,
                    'image_count': image_count,
                    'text_blocks': len(blocks),
                    'has_tables': self._detect_tables(page_text),
                }
                
                result['pages'].append(page_info)
                result['text_content'].append(page_text)
                total_words += word_count
                total_images += image_count
            
            result['document_info'] = {
                'total_words': total_words,
                'total_images': total_images,
                'average_words_per_page': total_words / len(doc) if len(doc) > 0 else 0,
            }
            
            # Generate HTML
            success = self.pdf_to_html(pdf_path, output_path, extract_images=True)
            result['success'] = success
            
            doc.close()
            logger.info(f"Advanced analysis completed for {pdf_path}")
            
            return result
            
        except Exception as e:
            logger.error(f"Error in advanced PDF conversion: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def html_to_pdf_with_quality(self, html_content: str, output_path: str, 
                                quality: str = 'high', from_file: bool = False) -> bool:
        """Convert HTML to PDF with quality presets"""
        options = QUALITY_PRESETS.get(quality, QUALITY_PRESETS['standard'])
        return self.html_to_pdf(html_content, output_path, from_file=from_file, 
                               custom_options=options)
    
    def _detect_tables(self, text: str) -> bool:
        """Simple table detection in text"""
        # Basic heuristic: look for multiple tab characters or aligned spaces
        lines = text.split('\n')
        tab_lines = sum(1 for line in lines if '\t' in line)
        return tab_lines > 2  # If more than 2 lines have tabs, likely a table
