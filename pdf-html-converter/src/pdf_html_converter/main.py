"""Command-line interface for PDF-HTML converter"""
import argparse
import sys
from pathlib import Path

from .core.converter import PDFHTMLConverter
from .core.advanced_converter import AdvancedPDFHTMLConverter
from .utils.logger import setup_logger
from .utils.file_handler import is_valid_pdf, is_valid_html, batch_find_files

logger = setup_logger(__name__)

def main():
    """Main CLI function"""
    parser = argparse.ArgumentParser(description="PDF-HTML Converter")
    parser.add_argument('--input', '-i', required=True, help='Input file or directory')
    parser.add_argument('--output', '-o', required=True, help='Output file or directory')
    parser.add_argument('--mode', '-m', choices=['pdf2html', 'html2pdf'], 
                       required=True, help='Conversion mode')
    parser.add_argument('--quality', '-q', choices=['draft', 'standard', 'high'], 
                       default='high', help='Quality preset for PDF output')
    parser.add_argument('--batch', '-b', action='store_true', 
                       help='Batch process directory')
    parser.add_argument('--advanced', '-a', action='store_true', 
                       help='Use advanced converter with analysis')
    
    args = parser.parse_args()
    
    # Initialize converter
    if args.advanced:
        converter = AdvancedPDFHTMLConverter()
    else:
        converter = PDFHTMLConverter()
    
    if args.batch:
        process_batch(converter, args)
    else:
        process_single(converter, args)

def process_single(converter, args):
    """Process single file conversion"""
    input_path = Path(args.input)
    output_path = Path(args.output)
    
    if not input_path.exists():
        logger.error(f"Input file does not exist: {input_path}")
        sys.exit(1)
    
    if args.mode == 'pdf2html':
        if not is_valid_pdf(str(input_path)):
            logger.error("Input file is not a valid PDF")
            sys.exit(1)
        
        if isinstance(converter, AdvancedPDFHTMLConverter):
            result = converter.pdf_to_html_with_analysis(str(input_path), str(output_path))
            if result['success']:
                logger.info(f"Document analysis: {result['document_info']}")
        else:
            success = converter.pdf_to_html(str(input_path), str(output_path))
            if not success:
                sys.exit(1)
    
    elif args.mode == 'html2pdf':
        if isinstance(converter, AdvancedPDFHTMLConverter):
            success = converter.html_to_pdf_with_quality(
                str(input_path), str(output_path), 
                quality=args.quality, from_file=True
            )
        else:
            success = converter.html_to_pdf(
                str(input_path), str(output_path), from_file=True
            )
        
        if not success:
            sys.exit(1)
    
    logger.info(f"Conversion completed: {output_path}")

def process_batch(converter, args):
    """Process batch conversion"""
    input_dir = Path(args.input)
    output_dir = Path(args.output)
    
    if not input_dir.exists():
        logger.error(f"Input directory does not exist: {input_dir}")
        sys.exit(1)
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    if args.mode == 'pdf2html':
        files = batch_find_files(str(input_dir), 'pdf')
        extension = '.html'
    else:
        files = batch_find_files(str(input_dir), 'html')
        extension = '.pdf'
    
    if not files:
        logger.warning("No files found for conversion")
        return
    
    logger.info(f"Found {len(files)} files for batch processing")
    
    for file_path in files:
        input_file = Path(file_path)
        output_file = output_dir / f"{input_file.stem}{extension}"
        
        logger.info(f"Processing: {input_file.name}")
        
        if args.mode == 'pdf2html':
            success = converter.pdf_to_html(str(input_file), str(output_file))
        else:
            success = converter.html_to_pdf(str(input_file), str(output_file), from_file=True)
        
        if success:
            logger.info(f"✅ Converted: {output_file.name}")
        else:
            logger.error(f"❌ Failed: {input_file.name}")

if __name__ == "__main__":
    main()
