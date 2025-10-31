"""Debug _layout_map contents"""
from music_parser import MusicXMLParser

parser = MusicXMLParser('temp/simplified.mxl')
parser._parse_raw_xml()
parser._parse_omr_file()
parser._build_layout_map()

print("=" * 80)
print("LAYOUT MAP CONTENTS")
print("=" * 80)

for key, value in sorted(parser._layout_map.items()):
    measure, note_idx, staff = key
    x, y = value
    print(f"Measure {measure}, Note {note_idx}, Staff {staff}: X={x:.1f}, Y={y:.1f}")

print(f"\nTotal entries: {len(parser._layout_map)}")
