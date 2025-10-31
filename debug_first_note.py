"""
Debug script to show exact position of first G#3 note
"""

from PIL import Image, ImageDraw, ImageFont
from music_parser import MusicXMLParser

# Parse to get first note coordinates
parser = MusicXMLParser('temp/p1.mxl')
notes = parser.parse()

# Get page dimensions
page_width, page_height = parser.get_page_dimensions()

# Load image
img = Image.open('p1.png')
draw = ImageDraw.Draw(img)

# Get scaling
scale_x = img.width / page_width
scale_y = img.height / page_height

print(f"Image: {img.width} x {img.height} pixels")
print(f"Page: {page_width} x {page_height} tenths")
print(f"Scaling: {scale_x:.3f} x {scale_y:.3f}")
print()

# Find first G#3 note
first_g_sharp = None
for note in notes:
    if note.pitch_name == 'G#' and note.octave == 3:
        first_g_sharp = note
        break

if first_g_sharp:
    # Calculate pixel position exactly as the annotator does
    x_px = int(first_g_sharp.x_position * scale_x)
    y_px = int(first_g_sharp.y_position * scale_y)

    # This is where the NOTE is calculated to be
    print(f"First G#3 found:")
    print(f"  X position: {first_g_sharp.x_position:.1f} tenths -> {x_px} pixels")
    print(f"  Y position: {first_g_sharp.y_position:.1f} tenths -> {y_px} pixels")
    print(f"  Measure: {first_g_sharp.measure_number}")
    print()

    # Draw a RED CIRCLE at the exact calculated note position
    radius = 15
    draw.ellipse([x_px - radius, y_px - radius, x_px + radius, y_px + radius],
                 fill=None, outline='red', width=3)

    # Draw crosshair at center
    draw.line([x_px - radius - 10, y_px, x_px + radius + 10, y_px], fill='red', width=2)
    draw.line([x_px, y_px - radius - 10, x_px, y_px + radius + 10], fill='red', width=2)

    # Add label
    try:
        font = ImageFont.truetype("arial.ttf", 20)
    except:
        font = ImageFont.load_default()

    draw.text((x_px + 25, y_px - 10), f"G#3 ({x_px}, {y_px})", fill='red', font=font)

    img.save('debug_first_G_sharp.png')
    print(f"Saved debug_first_G_sharp.png")
    print(f"RED CIRCLE shows where I calculated the first G#3 note to be")
    print(f"Check if the red circle is on the actual G#3 note head!")
else:
    print("No G#3 found!")
