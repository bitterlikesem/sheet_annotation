"""
Visualize actual note positions vs annotation positions
"""
from music_parser import MusicXMLParser
from PIL import Image, ImageDraw, ImageFont
import os

# Parse the MusicXML
parser = MusicXMLParser('temp/simplified.mxl')
notes = parser.parse()
page_width, page_height = parser.get_page_dimensions()

# Load image
image = Image.open('simplified.png').convert('RGB')
draw = ImageDraw.Draw(image)

# Calculate scaling
scale_x = image.width / page_width
scale_y = image.height / page_height

# Correction constants from image_annotator.py
X_SCALE = 1.286
X_OFFSET = -40.9
Y_SCALE = 0.114
Y_OFFSET = 347.9
TEXT_OFFSET_Y = -30

print("Position Analysis:")
print("=" * 100)
print(f"{'#':<4} {'Note':<8} {'Actual note position':<25} {'Annotation drawn at':<25} {'X match?':<10}")
print("=" * 100)

for i, note in enumerate(notes[:16], 1):
    # Where the note actually is (using scaled coordinates without correction)
    actual_x = int(note.x_position * scale_x)
    actual_y = int(note.y_position * scale_y)

    # Where the annotation is drawn (with correction formula)
    annot_x = int((note.x_position * scale_x) * X_SCALE + X_OFFSET)
    annot_y = int((note.y_position * scale_y) * Y_SCALE + Y_OFFSET + TEXT_OFFSET_Y)

    # Check if X coordinates match
    x_diff = abs(actual_x - annot_x)
    x_match = "YES" if x_diff < 10 else f"NO ({x_diff}px off)"

    print(f"{i:<4} {note.pitch_name}{note.octave:<6} "
          f"({actual_x:4}, {actual_y:4})              "
          f"({annot_x:4}, {annot_y:4})              "
          f"{x_match}")

    # Draw RED circle where note actually is
    draw.ellipse([actual_x-5, actual_y-5, actual_x+5, actual_y+5],
                 outline='red', width=2)

    # Draw BLUE circle where annotation is being drawn
    draw.ellipse([annot_x-5, annot_y-5, annot_x+5, annot_y+5],
                 outline='blue', width=2)

print("=" * 100)
print("\nRED circles = where notes actually are")
print("BLUE circles = where annotations are drawn")
print("\nSaving visualization to: position_comparison.png")

image.save('position_comparison.png')
print("Done!")
