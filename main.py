"""
Partituri Colorate - Main Application
Annotates sheet music with colored note names
"""

import argparse
import os
import sys
from pathlib import Path
from audiveris_integration import AudiverisProcessor
from music_parser import MusicXMLParser
from image_annotator import ImageAnnotator
from pdf_processor import PDFProcessor
from color_manager import ColorManager
from config import (
    TEMP_DIR, OUTPUT_SUFFIX, SUPPORTED_IMAGE_FORMATS,
    SUPPORTED_PDF_FORMAT
)


class PartituriColorate:
    """Main application class"""

    def __init__(self, notation_type='scientific'):
        self.notation_type = notation_type
        self.audiveris = AudiverisProcessor()
        self.color_manager = ColorManager()

    def process_file(self, input_file: str, output_file: str = None):
        """
        Process a sheet music file (PDF or image)

        Args:
            input_file: Path to input file
            output_file: Path to output file (optional)

        Returns:
            Path to output file
        """
        input_path = Path(input_file)

        if not input_path.exists():
            raise FileNotFoundError(f"Input file not found: {input_file}")

        # Determine file type
        file_ext = input_path.suffix.lower()

        # Generate output filename if not provided
        if output_file is None:
            output_file = self._generate_output_filename(input_path)

        print(f"\n{'='*60}")
        print(f"Processing: {input_path.name}")
        print(f"Notation: {self.notation_type}")
        print(f"{'='*60}\n")

        # Create temp directory
        os.makedirs(TEMP_DIR, exist_ok=True)

        try:
            if file_ext == SUPPORTED_PDF_FORMAT:
                result = self._process_pdf(input_path, output_file)
            elif file_ext in SUPPORTED_IMAGE_FORMATS:
                result = self._process_image(input_path, output_file)
            else:
                raise ValueError(
                    f"Unsupported file format: {file_ext}\n"
                    f"Supported formats: {SUPPORTED_IMAGE_FORMATS + [SUPPORTED_PDF_FORMAT]}"
                )

            print(f"\n{'='*60}")
            print(f"SUCCESS! Output saved to: {result}")
            print(f"{'='*60}\n")

            return result

        except Exception as e:
            print(f"\n{'='*60}")
            print(f"ERROR: {str(e)}")
            print(f"{'='*60}\n")
            raise

    def _process_image(self, input_path: Path, output_path: str) -> str:
        """Process a single image file"""
        # Step 1: Run Audiveris OMR
        musicxml_file = self.audiveris.process_sheet(str(input_path))

        # Step 2: Parse MusicXML
        parser = MusicXMLParser(musicxml_file)
        notes = parser.parse()

        if not notes:
            print("Warning: No notes detected in the sheet music")
            return None

        # Get page dimensions for coordinate scaling
        page_width, page_height = parser.get_page_dimensions()

        # Step 3: Annotate the image
        annotator = ImageAnnotator(str(input_path), self.notation_type)
        annotated_image = annotator.annotate_notes(notes, page_width, page_height)

        # Step 4: Save result
        annotator.save(output_path)

        return output_path

    def _process_pdf(self, input_path: Path, output_path: str) -> str:
        """Process a PDF file (potentially multi-page)"""
        # Step 1: Convert PDF to images
        with PDFProcessor(str(input_path)) as pdf_proc:
            images = pdf_proc.pdf_to_images(dpi=300)

        annotated_images = []

        # Process each page
        for page_num, image in enumerate(images):
            print(f"\n--- Processing Page {page_num + 1}/{len(images)} ---")

            # Save page as temporary image
            temp_image_path = os.path.join(TEMP_DIR, f"page_{page_num}.png")
            image.save(temp_image_path)

            # Run Audiveris on this page
            try:
                musicxml_file = self.audiveris.process_sheet(temp_image_path)

                # Parse MusicXML
                parser = MusicXMLParser(musicxml_file)
                notes = parser.parse()

                if notes:
                    # Get page dimensions
                    page_width, page_height = parser.get_page_dimensions()

                    # Annotate
                    annotator = ImageAnnotator(temp_image_path, self.notation_type)
                    annotated_image = annotator.annotate_notes(notes, page_width, page_height)
                    annotated_images.append(annotated_image)
                else:
                    print(f"Warning: No notes detected on page {page_num + 1}")
                    annotated_images.append(image)

            except Exception as e:
                print(f"Error processing page {page_num + 1}: {e}")
                print(f"Using original page without annotation")
                annotated_images.append(image)

        # Save as PDF
        PDFProcessor.images_to_pdf(annotated_images, output_path)

        return output_path

    def _generate_output_filename(self, input_path: Path) -> str:
        """Generate output filename from input filename"""
        output_dir = input_path.parent
        base_name = input_path.stem
        extension = input_path.suffix

        output_filename = f"{base_name}{OUTPUT_SUFFIX}{extension}"
        return str(output_dir / output_filename)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Partituri Colorate - Annotate sheet music with colored note names',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py sheet.pdf --notation scientific
  python main.py sheet.png --notation european -o output.png
  python main.py music.pdf --notation solfege

Notation Types:
  scientific - C4, D#5, Bb3 (black text)
  european   - Uses Unicode symbols and subscripts (colored by octave)
  solfege    - Do, Re, Mi with accidentals (colored by octave, Fixed Do)
        """
    )

    parser.add_argument(
        'input',
        nargs='?',
        help='Input file (PDF or image)'
    )

    parser.add_argument(
        '--notation', '-n',
        choices=['scientific', 'european', 'solfege'],
        default='scientific',
        help='Notation type (default: scientific)'
    )

    parser.add_argument(
        '--output', '-o',
        help='Output file path (default: <input>_annotated.<ext>)'
    )

    parser.add_argument(
        '--colors',
        action='store_true',
        help='Display color palette and exit'
    )

    args = parser.parse_args()

    # Show color palette if requested
    if args.colors:
        ColorManager.print_color_palette()
        return

    # Validate input file is provided
    if not args.input:
        print("Error: Input file is required")
        parser.print_help()
        sys.exit(1)

    # Validate input file exists
    if not os.path.exists(args.input):
        print(f"Error: Input file not found: {args.input}")
        sys.exit(1)

    # Process the file
    try:
        app = PartituriColorate(notation_type=args.notation)
        output_file = app.process_file(args.input, args.output)

        if output_file:
            print(f"\nDone! Check your output at: {output_file}")

    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\nFatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
