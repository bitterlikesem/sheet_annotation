# Partituri Colorate

Annotate sheet music with colored note names in multiple notation systems.

## Features

- **Multiple Notation Systems**: Scientific, European, and Solfège (Fixed Do)
- **Octave-Based Color Coding**: 9 unique colors for octaves 0-8
- **PDF & Image Support**: Process both PDF and image files (PNG, JPG, etc.)
- **Multi-page PDF**: Automatically processes all pages
- **Chord Handling**: Intelligent collision avoidance for simultaneous notes
- **Audiveris Integration**: Industry-standard OMR engine

## Installation

1. Ensure Python 3.12+ is installed
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Basic Usage

```bash
python main.py input.pdf --notation scientific
python main.py sheet.png --notation european
python main.py music.pdf --notation solfege
```

### Options

```bash
python main.py <input_file> [options]

Options:
  --notation, -n   Notation type: scientific, european, or solfege (default: scientific)
  --output, -o     Output file path (default: <input>_annotated.<ext>)
  --colors         Display color palette and exit
```

### Notation Types

1. **Scientific** (C4, D#5, Bb3)
   - Black text
   - Explicit octave numbers
   - Standard in academic contexts

2. **European** (C₄, D♯₅, B♭₃)
   - Colored by octave
   - Unicode musical symbols (♯, ♭)
   - Subscript octave numbers

3. **Solfège** (Do₄, Re♯₅, Mi♭₃)
   - Colored by octave
   - Fixed Do system (Do=C always)
   - Great for singers and ear training

## Color Palette

| Octave | Color | RGB |
|--------|-------|-----|
| 0 | Maroon | (128, 0, 0) |
| 1 | Red | (255, 0, 0) |
| 2 | Coral | (255, 99, 71) |
| 3 | Orange | (255, 165, 0) |
| 4 | Pink | (255, 192, 203) ← Middle C |
| 5 | Green | (0, 128, 0) |
| 6 | Cyan | (64, 224, 208) |
| 7 | Blue | (0, 0, 255) |
| 8 | Purple | (138, 43, 226) |

*Scientific notation uses black text for all octaves*

## Examples

```bash
# Process a PDF with scientific notation (black text)
python main.py beethoven.pdf --notation scientific

# Process an image with colored European notation
python main.py chopin.png --notation european -o chopin_colored.png

# Process with Solfège notation
python main.py mozart.pdf --notation solfege

# View the color palette
python main.py --colors
```

## Project Structure

```
partituri_colorate/
├── main.py                    # Main CLI application
├── config.py                  # Configuration and settings
├── audiveris_integration.py   # Audiveris OMR integration
├── music_parser.py            # MusicXML parser (music21)
├── notation_converter.py      # Notation system converters
├── color_manager.py           # Octave-based color management
├── image_annotator.py         # Image annotation with collision avoidance
├── pdf_processor.py           # PDF processing (PyMuPDF)
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## Requirements

- Python 3.12+
- Audiveris 5.6+ (installed at D:\Audi)
- See requirements.txt for Python packages

## Technical Details

### Pipeline

1. **OMR Processing**: Audiveris analyzes the sheet music
2. **MusicXML Parsing**: music21 extracts note information
3. **Notation Conversion**: Convert to chosen notation system
4. **Color Assignment**: Apply octave-based colors
5. **Image Annotation**: Draw note names with collision avoidance
6. **Output Generation**: Save as PDF or image

### Music Theory Handling

- Automatic clef recognition (Treble, Bass, Alto, Tenor)
- Key signature support
- Accidentals (sharps, flats, naturals)
- Chord detection and vertical stacking
- Ledger lines support

## Configuration

Edit `config.py` to customize:
- Color palette
- Font size and family
- Text positioning offsets
- Collision avoidance spacing
- Temporary file directory

## Troubleshooting

**Issue**: Audiveris not found
- Solution: Update `AUDIVERIS_PATH` in config.py

**Issue**: Notes not positioned correctly
- Solution: Adjust `TEXT_OFFSET_Y` and spacing in config.py

**Issue**: Font too small/large
- Solution: Modify `FONT_SIZE_BASE` in config.py

## License

Educational project for sheet music annotation.

## Credits

- **Audiveris**: OMR engine (https://github.com/Audiveris/audiveris)
- **music21**: Music theory library (http://web.mit.edu/music21/)
- **PyMuPDF**: PDF processing
- **Pillow**: Image manipulation
# sheet_annotation
