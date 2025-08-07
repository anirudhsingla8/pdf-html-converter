"""Enhanced PDF-HTML converter with backward compatibility"""
import fitz  # PyMuPDF
import pdfkit
import os
import base64
from pathlib import Path
from typing import Optional, Dict, Any

from ..utils.logger import setup_logger
from ..utils.file_handler import ensure_directory
from ..config.settings import PDF_TO_HTML_OPTIONS, HTML_TO_PDF_OPTIONS

logger = setup_logger(__name__)

class PDFHTMLConverter:
    """Enhanced PDF to HTML and HTML to PDF converter with layout preservation"""

    def __init__(self):
        self.pdf_to_html_options = PDF_TO_HTML_OPTIONS.copy()
        self.html_to_pdf_options = HTML_TO_PDF_OPTIONS.copy()

    def pdf_to_html(self, pdf_path: str, output_path: str, extract_images: bool = True) -> bool:
        """Standard PDF to HTML conversion (backward compatible)"""
        try:
            doc = fitz.open(pdf_path)

            # Prepare HTML content
            html_content = self._generate_html_structure()
            page_contents = []

            # Process each page
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)

                # Extract HTML with formatting
                page_html = page.get_text("html")

                # Extract images if requested
                if extract_images:
                    page_html = self._process_page_images(page, page_html, output_path, page_num)

                # Wrap page content
                page_content = f"""
                <div class="pdf-page" id="page-{page_num + 1}">
                    <h2>Page {page_num + 1}</h2>
                    {page_html}
                </div>
                """
                page_contents.append(page_content)

            # Combine all pages
            full_html = html_content.format(
                title=f"Converted from {os.path.basename(pdf_path)}",
                content="\n".join(page_contents)
            )

            # Ensure output directory exists
            ensure_directory(Path(output_path).parent)

            # Write HTML file
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(full_html)

            doc.close()
            logger.info(f"Successfully converted {pdf_path} to {output_path}")
            return True

        except Exception as e:
            logger.error(f"Error converting PDF to HTML: {str(e)}")
            return False

    def pdf_to_html_enhanced(self, pdf_path: str, output_path: str,
                           preserve_layout: bool = True, embed_images: bool = True) -> bool:
        """Enhanced PDF to HTML conversion with better layout preservation"""
        try:
            doc = fitz.open(pdf_path)

            # Generate enhanced HTML with better structure
            html_content = self._generate_enhanced_html_structure()
            page_contents = []

            for page_num in range(len(doc)):
                page = doc.load_page(page_num)

                if preserve_layout:
                    # Use block-based extraction for better layout
                    page_html = self._extract_page_with_layout(page, page_num, embed_images)
                else:
                    # Fallback to standard extraction
                    page_html = page.get_text("html")
                    if embed_images:
                        page_html = self._process_page_images(page, page_html, output_path, page_num)

                # Wrap page content with better structure
                page_content = f"""
                <div class="pdf-page" id="page-{page_num + 1}" 
                     style="width: {page.rect.width}px; min-height: {page.rect.height}px;">
                    <div class="page-header">
                        <h3>Page {page_num + 1}</h3>
                    </div>
                    <div class="page-content">
                        {page_html}
                    </div>
                </div>
                """
                page_contents.append(page_content)

            # Combine all pages with enhanced structure
            full_html = html_content.format(
                title=f"Enhanced: {os.path.basename(pdf_path)}",
                content="\n".join(page_contents),
                total_pages=len(doc)
            )

            # Ensure output directory exists
            ensure_directory(Path(output_path).parent)

            # Write HTML file
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(full_html)

            doc.close()
            logger.info(f"Enhanced conversion completed: {pdf_path} → {output_path}")
            return True

        except Exception as e:
            logger.error(f"Error in enhanced PDF to HTML conversion: {str(e)}")
            return False

    def _extract_page_with_layout(self, page, page_num: int, embed_images: bool) -> str:
        """Extract page content while preserving layout using text blocks"""
        try:
            # Get text blocks with position information
            text_dict = page.get_text("dict")
            blocks = text_dict["blocks"]

            # Process images first
            image_blocks = []
            if embed_images:
                image_list = page.get_images()
                for img_index, img in enumerate(image_list):
                    try:
                        img_bbox = page.get_image_bbox(img)
                        img_html = self._extract_image_as_base64(page, img, img_index)
                        if img_html and img_bbox:
                            image_blocks.append({
                                'content': img_html,
                                'bbox': img_bbox,
                                'x': img_bbox[0],
                                'y': img_bbox[1],
                                'width': img_bbox[2] - img_bbox[0],
                                'height': img_bbox[3] - img_bbox[1]
                            })
                    except:
                        continue

            # Build HTML with positioned elements
            positioned_elements = []

            for block in blocks:
                if "lines" in block:  # Text block
                    block_html = self._process_text_block(block)
                    if block_html.strip():
                        bbox = block["bbox"]
                        positioned_elements.append({
                            'type': 'text',
                            'content': block_html,
                            'x': bbox[0],
                            'y': bbox[1],
                            'width': bbox[2] - bbox[0],
                            'height': bbox[3] - bbox[1]
                        })

            # Add images to positioned elements
            for img_block in image_blocks:
                positioned_elements.append({
                    'type': 'image',
                    'content': img_block['content'],
                    'x': img_block['x'],
                    'y': img_block['y'],
                    'width': img_block['width'],
                    'height': img_block['height']
                })

            # Sort elements by vertical position (top to bottom)
            positioned_elements.sort(key=lambda x: x['y'])

            # Generate HTML with CSS positioning
            page_html = '<div class="page-layout" style="position: relative;">\n'

            for element in positioned_elements:
                style = f"""
                position: absolute;
                left: {element['x']:.1f}px;
                top: {element['y']:.1f}px;
                width: {element['width']:.1f}px;
                min-height: {element['height']:.1f}px;
                """

                page_html += f'<div class="{element["type"]}-block" style="{style}">\n'
                page_html += element['content']
                page_html += '</div>\n'

            page_html += '</div>'

            return page_html

        except Exception as e:
            logger.warning(f"Layout extraction failed for page {page_num}, using standard: {str(e)}")
            return page.get_text("html")

    def _process_text_block(self, block) -> str:
        """Process a text block maintaining formatting"""
        block_html = ""

        for line in block["lines"]:
            line_html = ""

            for span in line["spans"]:
                text = span["text"]
                size = span["size"]
                flags = span["flags"]

                # Apply formatting based on font properties
                style_parts = [f"font-size: {size:.1f}px"]

                if flags & 2**4:  # Bold
                    style_parts.append("font-weight: bold")

                if flags & 2**1:  # Italic
                    style_parts.append("font-style: italic")

                style_attr = f' style="{"; ".join(style_parts)}"'
                line_html += f'<span{style_attr}>{text}</span>'

            if line_html.strip():
                block_html += f'<div class="text-line">{line_html}</div>\n'

        return block_html

    def _extract_image_as_base64(self, page, img, img_index: int) -> str:
        """Extract image and convert to base64 for embedding"""
        try:
            xref = img[0]
            pix = fitz.Pixmap(page.parent, xref)

            if pix.n - pix.alpha < 4:  # GRAY or RGB
                img_data = pix.tobytes("png")
                img_base64 = base64.b64encode(img_data).decode()

                pix = None  # Release memory

                return f'<img src="data:image/png;base64,{img_base64}" alt="Image {img_index + 1}" style="max-width: 100%; height: auto;" />'

            pix = None
            return ""

        except Exception as e:
            logger.warning(f"Could not extract image {img_index}: {str(e)}")
            return ""

    def html_to_pdf(self, html_content: str, output_path: str,
                   from_file: bool = False, custom_options: Optional[Dict] = None) -> bool:
        """Convert HTML to PDF with high quality using wkhtmltopdf"""
        try:
            # Merge custom options with defaults
            options = self.html_to_pdf_options.copy()
            if custom_options:
                options.update(custom_options)

            # Ensure output directory exists
            ensure_directory(Path(output_path).parent)

            # Convert based on source type
            if from_file:
                if html_content.startswith('http'):
                    pdfkit.from_url(html_content, output_path, options=options)
                else:
                    pdfkit.from_file(html_content, output_path, options=options)
            else:
                pdfkit.from_string(html_content, output_path, options=options)

            logger.info(f"Successfully converted HTML to {output_path}")
            return True

        except Exception as e:
            logger.error(f"Error converting HTML to PDF: {str(e)}")
            return False

    def _generate_html_structure(self) -> str:
        """Generate basic HTML structure with styling"""
        return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            line-height: 1.6;
            margin: 20px;
            background-color: #f5f5f5;
        }}
        .pdf-page {{
            background: white;
            margin: 20px 0;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            page-break-after: always;
        }}
        .pdf-page h2 {{
            color: #333;
            border-bottom: 2px solid #007acc;
            padding-bottom: 10px;
        }}
        img {{
            max-width: 100%;
            height: auto;
            border-radius: 4px;
        }}
    </style>
</head>
<body>
{content}
</body>
</html>"""

    def _generate_enhanced_html_structure(self) -> str:
        """Generate enhanced HTML structure with better CSS"""
        return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.4;
            background-color: #f8f9fa;
            color: #333;
            padding: 20px;
        }}
        
        .pdf-page {{
            background: white;
            margin: 20px auto;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            page-break-after: always;
            position: relative;
            overflow: hidden;
            max-width: 1000px;
        }}
        
        .page-header {{
            background: #007acc;
            color: white;
            padding: 10px 20px;
            margin: -20px -20px 20px -20px;
            border-radius: 8px 8px 0 0;
        }}
        
        .page-header h3 {{
            margin: 0;
            font-size: 1.1em;
        }}
        
        .page-content {{
            position: relative;
            min-height: 400px;
        }}
        
        .page-layout {{
            position: relative;
            width: 100%;
            min-height: 500px;
        }}
        
        .text-block {{
            position: absolute;
            z-index: 1;
        }}
        
        .image-block {{
            position: absolute;
            z-index: 2;
            border: 1px solid #ddd;
            border-radius: 4px;
            overflow: hidden;
        }}
        
        .text-line {{
            margin: 1px 0;
            line-height: 1.2;
        }}
        
        img {{
            max-width: 100%;
            height: auto;
            display: block;
        }}
    </style>
</head>
<body>
    <div style="max-width: 1200px; margin: 0 auto;">
        <h1 style="text-align: center; margin-bottom: 30px;">{title}</h1>
        <p style="text-align: center; color: #666; margin-bottom: 20px;">Total Pages: {total_pages}</p>
        {content}
    </div>
</body>
</html>"""

    def _process_page_images(self, page, page_html: str, output_dir: str, page_num: int) -> str:
        """Extract and embed images from PDF page (basic method)"""
        try:
            # Create images directory
            img_dir = Path(output_dir).parent / "images"
            ensure_directory(img_dir)

            # Get image list from page
            image_list = page.get_images()

            for img_index, img in enumerate(image_list):
                # Extract image
                xref = img[0]
                pix = fitz.Pixmap(page.parent, xref)

                if pix.n - pix.alpha < 4:  # GRAY or RGB
                    img_filename = f"page_{page_num + 1}_img_{img_index + 1}.png"
                    img_path = img_dir / img_filename
                    pix.save(str(img_path))

                    # Update HTML to reference local image
                    page_html = page_html.replace(
                        f'src="img{img_index}"',
                        f'src="images/{img_filename}"'
                    )

                pix = None  # Release memory

            return page_html

        except Exception as e:
            logger.warning(f"Could not process images for page {page_num}: {str(e)}")
            return page_html
