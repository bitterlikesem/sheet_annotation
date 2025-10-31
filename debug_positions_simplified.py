"""
Debug script to compare note positions vs annotation positions
"""
from music_parser import MusicXMLParser
from PIL import Image

# Parse the MusicXML
parser = MusicXMLParser('temp/simplified.mxl')
notes = parser.parse()
page_width, page_height = parser.get_page_dimensions()

print(f"Page dimensions: {page_width} x {page_height} tenths")

# Load the image to get pixel dimensions
image = Image.open('simplified.png')
print(f"Image dimensions: {image.width} x {image.height} pixels")

# Calculate scaling
scale_x = image.width / page_width
scale_y = image.height / page_height
print(f"Scaling factors: {scale_x:.3f} x {scale_y:.3f} pixels per tenth\n")

# Hardcoded correction from image_annotator.py
X_SCALE = 1.286
X_OFFSET = -40.9
Y_SCALE = 0.114
Y_OFFSET = 347.9
TEXT_OFFSET_Y = -30

print("=" * 80)
print(f"{'Note':<8} {'MusicXML (tenths)':<25} {'After scale':<25} {'After correction':<25}")
print("=" * 80)

for i, note in enumerate(notes[:16], 1):
    # Step 1: MusicXML coordinates in tenths
    xml_x = note.x_position
    xml_y = note.y_position

    # Step 2: After scaling to pixels
    scaled_x = xml_x * scale_x
    scaled_y = xml_y * scale_y

    # Step 3: After correction formula
    final_x = int(scaled_x * X_SCALE + X_OFFSET)
    final_y = int(scaled_y * Y_SCALE + Y_OFFSET + TEXT_OFFSET_Y)

    print(f"{note.pitch_name}{note.octave:<6} "
          f"({xml_x:6.1f}, {xml_y:6.1f})       "
          f"({scaled_x:6.1f}, {scaled_y:6.1f})       "
          f"({final_x:6}, {final_y:6})")

print("\n" + "=" * 80)
print("The 'After correction' column shows where annotations are actually drawn.")
print("=" * 80)
