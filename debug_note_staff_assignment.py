"""
Debug note-to-OMR-chord matching
"""
from music_parser import MusicXMLParser

parser = MusicXMLParser('temp/simplified.mxl')
notes = parser.parse()

print("=" * 80)
print("NOTE ASSIGNMENT FROM MUSICXML")
print("=" * 80)

for i, note in enumerate(notes, 1):
    print(f"{i:2}. {note.pitch_name}{note.octave:<4} Staff={note.staff}, "
          f"Measure={note.measure_number}, "
          f"OMR pos=({int(note.x_position)}, {int(note.y_position)})")

print("\n" + "=" * 80)
print("OMR CHORD POSITIONS BY STAFF")
print("=" * 80)

for staff, positions in parser._omr_positions.items():
    print(f"\nStaff {staff}: {len(positions)} chords")
    for i, pos in enumerate(positions):
        print(f"  {i}. Center=({pos['center_x']}, {pos['center_y']}), "
              f"Height={pos['height']}px")
