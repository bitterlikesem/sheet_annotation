"""
Debug script to visualize note coordinates
"""

from music_parser import MusicXMLParser
from PIL import Image, ImageDraw, ImageFont

# Parse the MusicXML
parser = MusicXMLParser('temp/p1.mxl')
notes = parser.parse()

page_width, page_height = parser.get_page_dimensions()

print(f"\nPage dimensions: {page_width} x {page_height} tenths")

# Load image
img = Image.open('p1.png')
print(f"Image dimensions: {img.width} x {img.height} pixels")

scale_x = img.width / page_width
scale_y = img.height / page_height

print(f"Scaling: {scale_x:.3f} x {scale_y:.3f}\n")

# Print first 10 notes with coordinates
print("First 10 notes:")
print(f"{'Note':<10} {'Oct':<5} {'Measure':<10} {'X(tenths)':<12} {'Y(tenths)':<12} {'X(px)':<10} {'Y(px)':<10}")
print("-" * 80)

for i, note in enumerate(notes[:10]):
    x_px = int(note.x_position * scale_x)
    y_px = int(note.y_position * scale_y) if note.y_position else 0
    y_final = img.height - y_px

    print(f"{note.pitch_name:<10} {note.octave:<5} {note.measure_number:<10} "
          f"{note.x_position:<12.1f} {note.y_position:<12.1f} "
          f"{x_px:<10} {y_final:<10}")

# Draw dots at calculated positions for first 20 notes
draw = ImageDraw.Draw(img)
for i, note in enumerate(notes[:20]):
    x_px = int(note.x_position * scale_x)
    y_px = int(note.y_position * scale_y) if note.y_position else 0
    y_final = img.height - y_px - 30  # With offset

    # Draw a red circle at each position
    radius = 5
    draw.ellipse([x_px-radius, y_final-radius, x_px+radius, y_final+radius],
                 fill='red', outline='red')

img.save('debug_positions.png')
print("\nDebug image saved as debug_positions.png with red dots showing calculated positions")
