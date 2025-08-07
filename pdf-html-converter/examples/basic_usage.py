"""Enhanced usage examples with better layout preservation"""
import sys
from pathlib import Path

# Add src to path for imports
sys.path.append(str(Path(__file__).parent.parent / "src"))

from pdf_html_converter.core.converter import PDFHTMLConverter

def main():
    # Initialize converter
    converter = PDFHTMLConverter()

    # Example 1: Enhanced PDF to HTML with layout preservation
    print("=== Enhanced PDF to HTML Conversion ===")
    pdf_file = "input/sample.pdf"  # Place your PDF here
    html_output = "output/enhanced_conversion.html"

    # Use the enhanced method
    success = converter.pdf_to_html_enhanced(
        pdf_file,
        html_output,
        preserve_layout=True,  # Preserve original layout
        embed_images=True      # Embed images as base64
    )

    if success:
        print(f"✅ Enhanced PDF conversion completed: {html_output}")
        print("📱 The HTML includes responsive design for mobile viewing")
        print("🖼️ Images are embedded and properly positioned")
        print("📐 Layout structure is preserved with CSS positioning")
    else:
        print("❌ Enhanced conversion failed, check if PDF file exists")

if __name__ == "__main__":
    main()
