"""
Display detected notes from Audiveris .omr file
"""
import zipfile
import xml.etree.ElementTree as ET

omr_file = 'temp/simplified.omr'

print("=" * 80)
print("DETECTED NOTES FROM AUDIVERIS .omr FILE")
print("=" * 80)

with zipfile.ZipFile(omr_file, 'r') as zip_ref:
    sheet_files = [f for f in zip_ref.namelist() if 'sheet#' in f and f.endswith('.xml')]

    with zip_ref.open(sheet_files[0]) as xml_file:
        root = ET.parse(xml_file).getroot()

        # Find all head-chord elements
        head_chords = root.findall('.//head-chord')

        print(f"\nFound {len(head_chords)} note head chords\n")

        note_count = 0

        for chord_idx, chord in enumerate(head_chords, 1):
            print(f"Chord #{chord_idx}:")

            # Get chord bounds
            chord_bounds = chord.find('bounds')
            if chord_bounds is not None:
                cx = chord_bounds.get('x')
                cy = chord_bounds.get('y')
                cw = chord_bounds.get('w')
                ch = chord_bounds.get('h')

                # Calculate center
                center_x = int(cx) + int(cw) // 2
                center_y = int(cy) + int(ch) // 2

                print(f"  Bounds: ({cx}, {cy}, {cw}, {ch})")
                print(f"  Center: ({center_x}, {center_y})")

            # Find all notes in this chord
            notes_elem = chord.find('notes')
            if notes_elem is not None:
                notes = notes_elem.findall('note')
                print(f"  Contains {len(notes)} note(s):")

                for note_idx, note in enumerate(notes, 1):
                    note_count += 1
                    step = note.find('step')
                    octave = note.find('octave')
                    alter = note.find('alter')

                    if step is not None and octave is not None:
                        step_val = step.text
                        octave_val = octave.text
                        alter_val = alter.text if alter is not None else "0"

                        # Format accidental
                        if alter_val == "1":
                            accidental = "#"
                        elif alter_val == "-1":
                            accidental = "b"
                        else:
                            accidental = ""

                        print(f"    {note_idx}. {step_val}{accidental}{octave_val}")

            print()

        print("=" * 80)
        print(f"TOTAL NOTES DETECTED: {note_count}")
        print("=" * 80)
