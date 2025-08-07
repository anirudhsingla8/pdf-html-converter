"""Batch conversion examples"""
import sys
from pathlib import Path

# Add src to path for imports
sys.path.append(str(Path(__file__).parent.parent / "src"))

from pdf_html_converter import PDFHTMLConverter
from pdf_html_converter.utils.file_handler import batch_find_files

def main():
    converter = PDFHTMLConverter()
    
    # Example: Batch convert all PDFs in a directory
    input_dir = "input_pdfs"
    output_dir = Path("output_html")
    output_dir.mkdir(exist_ok=True)
    
    # Find all PDF files
    pdf_files = batch_find_files(input_dir, "pdf")
    
    print(f"Found {len(pdf_files)} PDF files for conversion")
    
    for pdf_file in pdf_files:
        pdf_path = Path(pdf_file)
        html_output = output_dir / f"{pdf_path.stem}.html"
        
        print(f"Converting: {pdf_path.name}")
        success = converter.pdf_to_html(str(pdf_path), str(html_output))
        
        if success:
            print(f"✅ Converted: {html_output.name}")
        else:
            print(f"❌ Failed: {pdf_path.name}")

if __name__ == "__main__":
    main()
