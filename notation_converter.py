"""
Notation Converter Module
Converts note information to different notation systems:
- Scientific notation (C4, D#5, Bb3)
- European notation (C₄, D♯₅, B♭₃)
- Solfège notation (Do₄, Re₄, Mi₄) - Fixed Do
"""

from music_parser import NoteInfo


class NotationConverter:
    """Convert notes to different notation systems"""

    # Solfège mapping (Fixed Do: Do=C always)
    SOLFEGE_MAP = {
        'C': 'Do',
        'D': 'Re',
        'E': 'Mi',
        'F': 'Fa',
        'G': 'Sol',
        'A': 'La',
        'B': 'Si'
    }

    # Unicode musical symbols
    SHARP_UNICODE = '♯'
    FLAT_UNICODE = '♭'
    NATURAL_UNICODE = '♮'

    # Subscript numbers for octaves (Unicode)
    SUBSCRIPT_MAP = {
        '0': '₀', '1': '₁', '2': '₂', '3': '₃', '4': '₄',
        '5': '₅', '6': '₆', '7': '₇', '8': '₈', '9': '₉'
    }

    @staticmethod
    def to_scientific(note_info: NoteInfo) -> str:
        """
        Convert to scientific notation
        Examples: C4, D#5, Bb3
        """
        pitch = note_info.pitch_name
        octave = note_info.octave

        # Replace accidentals with ASCII
        pitch = pitch.replace('-', 'b')  # music21 uses '-' for flats
        pitch = pitch.replace('#', '#')

        return f"{pitch}{octave}"

    @staticmethod
    def to_european(note_info: NoteInfo) -> str:
        """
        Convert to European notation with Unicode symbols
        Examples: C₄, D♯₅, B♭₃
        """
        step = note_info.step
        alter = note_info.alter
        octave = note_info.octave

        # Add accidental symbol
        accidental = ''
        if alter == 1:
            accidental = NotationConverter.SHARP_UNICODE
        elif alter == -1:
            accidental = NotationConverter.FLAT_UNICODE

        # Convert octave to subscript
        octave_subscript = ''.join(
            NotationConverter.SUBSCRIPT_MAP.get(d, d)
            for d in str(octave)
        )

        return f"{step}{accidental}{octave_subscript}"

    @staticmethod
    def to_solfege(note_info: NoteInfo) -> str:
        """
        Convert to Solfège notation (Fixed Do)
        Examples: Do₄, Re♯₅, Mi♭₃
        """
        step = note_info.step
        alter = note_info.alter
        octave = note_info.octave

        # Get solfège syllable
        solfege = NotationConverter.SOLFEGE_MAP.get(step, step)

        # Add accidental symbol
        accidental = ''
        if alter == 1:
            accidental = NotationConverter.SHARP_UNICODE
        elif alter == -1:
            accidental = NotationConverter.FLAT_UNICODE

        # Convert octave to subscript
        octave_subscript = ''.join(
            NotationConverter.SUBSCRIPT_MAP.get(d, d)
            for d in str(octave)
        )

        return f"{solfege}{accidental}{octave_subscript}"

    @staticmethod
    def convert(note_info: NoteInfo, notation_type: str) -> str:
        """
        Convert note to specified notation type

        Args:
            note_info: NoteInfo object
            notation_type: 'scientific', 'european', or 'solfege'

        Returns:
            Formatted note string
        """
        notation_type = notation_type.lower()

        if notation_type == 'scientific':
            return NotationConverter.to_scientific(note_info)
        elif notation_type == 'european':
            return NotationConverter.to_european(note_info)
        elif notation_type == 'solfege':
            return NotationConverter.to_solfege(note_info)
        else:
            raise ValueError(
                f"Unknown notation type: {notation_type}. "
                f"Use 'scientific', 'european', or 'solfege'"
            )


def safe_print(text):
    """Print text with fallback for Unicode encoding issues on Windows console"""
    try:
        print(text)
    except UnicodeEncodeError:
        # Fallback: encode to ASCII with replacements
        print(text.encode('ascii', errors='replace').decode('ascii'))


def test_converter():
    """Test the notation converter"""
    from music_parser import NoteInfo
    import sys

    # Try to set UTF-8 encoding for console (Windows)
    if sys.platform == 'win32':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except:
            pass

    # Create test notes
    test_notes = [
        NoteInfo('C', 4, 'C', 0, 0, 0, 1),      # Middle C
        NoteInfo('D#', 5, 'D', 1, 0, 0, 1),     # D# in octave 5
        NoteInfo('Bb', 3, 'B', -1, 0, 0, 1),    # Bb in octave 3
        NoteInfo('F', 4, 'F', 0, 0, 0, 1),      # F natural
    ]

    print("=== Notation Converter Test ===\n")

    for note in test_notes:
        scientific = NotationConverter.to_scientific(note)
        european = NotationConverter.to_european(note)
        solfege = NotationConverter.to_solfege(note)

        safe_print(f"Original: {note.pitch_name}{note.octave}")
        safe_print(f"  Scientific: {scientific}")
        safe_print(f"  European:   {european}")
        safe_print(f"  Solfege:    {solfege}")
        print()


if __name__ == "__main__":
    test_converter()
