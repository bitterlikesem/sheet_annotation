"""
Color Manager Module
Manages octave-based color coding for musical notes
"""

from config import OCTAVE_COLORS, DEFAULT_COLOR, SCIENTIFIC_NOTATION_COLOR


class ColorManager:
    """Manages color assignment based on octave and notation type"""

    def __init__(self):
        self.octave_colors = OCTAVE_COLORS
        self.default_color = DEFAULT_COLOR
        self.scientific_color = SCIENTIFIC_NOTATION_COLOR

    def get_color_for_note(self, octave: int, notation_type: str) -> tuple:
        """
        Get the appropriate color for a note based on octave and notation type

        Args:
            octave: The octave number (0-8)
            notation_type: 'scientific', 'european', or 'solfege'

        Returns:
            RGB tuple (r, g, b)
        """
        # Scientific notation always uses black
        if notation_type == 'scientific':
            return self.scientific_color

        # For European and Solfège, use octave-based colors
        return self.octave_colors.get(octave, self.default_color)

    def get_color_name(self, octave: int) -> str:
        """Get a human-readable name for the octave color"""
        color_names = {
            0: 'Maroon',
            1: 'Red',
            2: 'Coral',
            3: 'Orange',
            4: 'Pink',
            5: 'Green',
            6: 'Cyan',
            7: 'Blue',
            8: 'Purple'
        }
        return color_names.get(octave, 'Purple')

    def get_all_colors(self):
        """Get all octave-to-color mappings"""
        return self.octave_colors.copy()

    @staticmethod
    def rgb_to_hex(rgb: tuple) -> str:
        """Convert RGB tuple to hex color code"""
        return '#{:02x}{:02x}{:02x}'.format(*rgb)

    @staticmethod
    def print_color_palette():
        """Print the color palette for reference"""
        print("\n=== Color Palette by Octave ===\n")
        manager = ColorManager()

        for octave in range(9):
            color = manager.octave_colors.get(octave, manager.default_color)
            color_name = manager.get_color_name(octave)
            hex_color = manager.rgb_to_hex(color)

            print(f"Octave {octave}: {color_name:12} RGB{color} {hex_color}")

        print(f"\nScientific notation: Black RGB{manager.scientific_color}")
        print()


def safe_print(text):
    """Print text with fallback for Unicode encoding issues on Windows console"""
    try:
        print(text)
    except UnicodeEncodeError:
        # Fallback: encode to ASCII with replacements
        print(text.encode('ascii', errors='replace').decode('ascii'))


def test_color_manager():
    """Test the color manager"""
    import sys

    # Try to set UTF-8 encoding for console (Windows)
    if sys.platform == 'win32':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except:
            pass

    manager = ColorManager()

    # Print the color palette
    ColorManager.print_color_palette()

    # Test color retrieval
    print("=== Color Tests ===\n")

    test_cases = [
        (4, 'scientific', 'Middle C in scientific'),
        (4, 'european', 'Middle C in European'),
        (4, 'solfege', 'Middle C in Solfege'),
        (6, 'european', 'High note'),
        (2, 'solfege', 'Low note'),
    ]

    for octave, notation, description in test_cases:
        color = manager.get_color_for_note(octave, notation)
        hex_color = manager.rgb_to_hex(color)
        safe_print(f"{description:30} -> RGB{color} {hex_color}")


if __name__ == "__main__":
    test_color_manager()
