"""
PDF Processor Module
Handles PDF input/output and multi-page processing
"""

import fitz  # PyMuPDF
from PIL import Image
import io
from pathlib import Path
from typing import List


class PDFProcessor:
    """Handles PDF to image conversion and image to PDF conversion"""

    def __init__(self, pdf_path: str = None):
        self.pdf_path = pdf_path
        self.pdf_doc = None
        if pdf_path:
            self._load_pdf()

    def _load_pdf(self):
        """Load PDF document"""
        try:
            self.pdf_doc = fitz.open(self.pdf_path)
            print(f"Loaded PDF: {self.pdf_path} ({len(self.pdf_doc)} pages)")
        except Exception as e:
            raise RuntimeError(f"Failed to load PDF: {str(e)}")

    def pdf_to_images(self, dpi: int = 300) -> List[Image.Image]:
        """
        Convert PDF pages to PIL Images

        Args:
            dpi: Resolution for rendering (default 300 for high quality)

        Returns:
            List of PIL Images, one per page
        """
        if not self.pdf_doc:
            raise RuntimeError("No PDF loaded")

        images = []
        zoom = dpi / 72  # PDF default is 72 DPI
        mat = fitz.Matrix(zoom, zoom)

        print(f"Converting PDF to images at {dpi} DPI...")

        for page_num in range(len(self.pdf_doc)):
            page = self.pdf_doc[page_num]

            # Render page to pixmap
            pix = page.get_pixmap(matrix=mat)

            # Convert to PIL Image
            img_data = pix.tobytes("png")
            img = Image.open(io.BytesIO(img_data))
            images.append(img)

            print(f"  Page {page_num + 1}/{len(self.pdf_doc)} converted")

        return images

    def extract_page_as_image(self, page_num: int, dpi: int = 300) -> Image.Image:
        """
        Extract a single page as an image

        Args:
            page_num: Page number (0-indexed)
            dpi: Resolution for rendering

        Returns:
            PIL Image of the page
        """
        if not self.pdf_doc:
            raise RuntimeError("No PDF loaded")

        if page_num >= len(self.pdf_doc) or page_num < 0:
            raise ValueError(f"Invalid page number: {page_num}")

        zoom = dpi / 72
        mat = fitz.Matrix(zoom, zoom)

        page = self.pdf_doc[page_num]
        pix = page.get_pixmap(matrix=mat)

        img_data = pix.tobytes("png")
        img = Image.open(io.BytesIO(img_data))

        return img

    @staticmethod
    def images_to_pdf(images: List[Image.Image], output_path: str):
        """
        Convert a list of PIL Images to a PDF

        Args:
            images: List of PIL Images
            output_path: Path for output PDF file
        """
        if not images:
            raise ValueError("No images provided")

        print(f"Creating PDF with {len(images)} pages...")

        # Convert all images to RGB mode (required for PDF)
        rgb_images = []
        for img in images:
            if img.mode != 'RGB':
                img = img.convert('RGB')
            rgb_images.append(img)

        # Save as PDF
        rgb_images[0].save(
            output_path,
            save_all=True,
            append_images=rgb_images[1:] if len(rgb_images) > 1 else [],
            resolution=300.0
        )

        print(f"PDF saved to: {output_path}")

    @staticmethod
    def image_to_pdf(image: Image.Image, output_path: str):
        """
        Convert a single PIL Image to PDF

        Args:
            image: PIL Image
            output_path: Path for output PDF file
        """
        PDFProcessor.images_to_pdf([image], output_path)

    def close(self):
        """Close the PDF document"""
        if self.pdf_doc:
            self.pdf_doc.close()

    def __enter__(self):
        """Context manager entry"""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()


def test_pdf_processor(pdf_path: str = None):
    """Test the PDF processor"""
    if pdf_path:
        with PDFProcessor(pdf_path) as proc:
            images = proc.pdf_to_images(dpi=150)  # Lower DPI for testing
            print(f"Successfully converted {len(images)} pages")
            print(f"First page size: {images[0].size}")
    else:
        print("PDF Processor module loaded successfully")
        print("Usage: python pdf_processor.py <pdf_file>")


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        test_pdf_processor(sys.argv[1])
    else:
        test_pdf_processor()
