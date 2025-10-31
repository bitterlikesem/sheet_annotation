# Quick Start Guide - Partituri Colorate

## Installation Complete ✓

All dependencies are installed and tested. The application is ready to use!

## Basic Usage

### 1. View Color Palette
```bash
python main.py --colors
```

### 2. Process a Sheet Music File

**Scientific Notation (black text):**
```bash
python main.py your_sheet.pdf --notation scientific
```

**European Notation (colored with Unicode symbols):**
```bash
python main.py your_sheet.pdf --notation european
```

**Solfège Notation (colored, Fixed Do):**
```bash
python main.py your_sheet.pdf --notation solfege
```

### 3. Specify Output File
```bash
python main.py input.pdf --notation scientific -o output.pdf
```

## Supported Input Formats

- **PDF**: `.pdf` (single or multi-page)
- **Images**: `.png`, `.jpg`, `.jpeg`, `.bmp`, `.tiff`

## Output

- Same format as input by default
- File named: `<original_name>_annotated.<ext>`
- Example: `beethoven.pdf` → `beethoven_annotated.pdf`

## Color Coding by Octave

| Octave | Color | Notes |
|--------|-------|-------|
| 0 | Maroon | Lowest notes |
| 1 | Red | |
| 2 | Coral | |
| 3 | Orange | |
| 4 | Pink | **Middle C octave** |
| 5 | Green | |
| 6 | Cyan | |
| 7 | Blue | |
| 8 | Purple | Highest notes |

**Note:** Scientific notation uses black text regardless of octave

## How It Works

1. **Audiveris** analyzes the sheet music image
2. **music21** extracts note information from MusicXML
3. **Application** converts notes to your chosen notation
4. **Color Manager** assigns colors based on octave
5. **Image Annotator** draws labels with collision avoidance
6. **Output** is saved as annotated PDF/image

## Testing Modules Individually

Each module can be tested independently:

```bash
# Test color palette
python color_manager.py

# Test notation converter
python notation_converter.py

# Test Audiveris integration
python audiveris_integration.py
```

## Troubleshooting

**Q: Notes not detected?**
- A: Ensure the sheet music is clear and high-resolution
- A: Audiveris works best with printed (not handwritten) music

**Q: Text positioning off?**
- A: Edit `config.py` and adjust `TEXT_OFFSET_Y`

**Q: Font too small/large?**
- A: Edit `config.py` and change `FONT_SIZE_BASE`

**Q: Want different colors?**
- A: Edit `OCTAVE_COLORS` dictionary in `config.py`

## Configuration

All settings can be customized in `config.py`:
- Color palette
- Font size and family
- Text positioning
- Collision avoidance spacing
- Temporary file directory

## Project Structure

```
partituri_colorate/
├── main.py                    # Main CLI application
├── config.py                  # All configuration settings
├── audiveris_integration.py   # Audiveris OMR wrapper
├── music_parser.py            # MusicXML parser
├── notation_converter.py      # Notation system converters
├── color_manager.py           # Octave-based colors
├── image_annotator.py         # Image annotation engine
├── pdf_processor.py           # PDF processing
├── requirements.txt           # Python dependencies
├── README.md                  # Full documentation
└── USAGE.md                   # This file
```

## Next Steps

1. Find or create a test sheet music PDF/image
2. Run: `python main.py test_sheet.pdf --notation scientific`
3. Check the output: `test_sheet_annotated.pdf`
4. Experiment with different notation types!

## Need Help?

Run `python main.py --help` for full command-line options.

Enjoy annotating your sheet music! 🎵
