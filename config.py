"""
Configuration file for Partituri Colorate
Contains color schemes, paths, and global settings
"""

import os

# Audiveris Configuration
AUDIVERIS_PATH = r"D:\Audi\Audiveris.exe"

# Color Palette by Octave (RGB tuples) - 9 unique colors for octaves 0-8
OCTAVE_COLORS = {
    0: (128, 0, 0),      # Maroon (dark red-brown)
    1: (255, 0, 0),      # Red
    2: (255, 99, 71),    # Orange-Red/Coral
    3: (255, 165, 0),    # Orange
    4: (255, 192, 203),  # Pink (Middle C octave)
    5: (0, 128, 0),      # Green
    6: (64, 224, 208),   # Cyan/Turquoise
    7: (0, 0, 255),      # Blue
    8: (138, 43, 226),   # Purple/Violet
}

# Default color for notes outside the range
DEFAULT_COLOR = (138, 43, 226)  # Purple

# Text color for scientific notation (black)
SCIENTIFIC_NOTATION_COLOR = (0, 0, 0)  # Black

# Font Configuration
FONT_SIZE_BASE = 14  # Base font size in pixels
FONT_FAMILY = None   # None = system default, or specify path to .ttf file

# Chord Collision Avoidance
VERTICAL_SPACING = 20    # Pixels between stacked note labels in chords
HORIZONTAL_OFFSET = 15   # Horizontal offset for very close notes

# Text positioning
TEXT_OFFSET_Y = -30      # Pixels above the note head

# Output Configuration
OUTPUT_SUFFIX = "_annotated"  # Suffix added to output files
DEFAULT_OUTPUT_FORMAT = "same"  # "same", "png", "pdf"

# Temporary directory for intermediate files
TEMP_DIR = os.path.join(os.path.dirname(__file__), "temp")

# Supported input formats
SUPPORTED_IMAGE_FORMATS = ['.png', '.jpg', '.jpeg', '.bmp', '.tiff']
SUPPORTED_PDF_FORMAT = '.pdf'
