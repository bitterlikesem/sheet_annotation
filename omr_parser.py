"""
Parse Audiveris .omr file to extract exact note positions
"""

import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path


def extract_note_positions_from_omr(omr_file):
    """
    Extract exact pixel positions of notes from Audiveris .omr file

    Returns:
        dict: {(measure_num, note_index): (x_pixels, y_pixels, pitch)}
    """
    note_positions = {}

    # Extract and parse the sheet XML
    with zipfile.ZipFile(omr_file, 'r') as zip_ref:
        # Find sheet XML file
        sheet_files = [f for f in zip_ref.namelist() if 'sheet#' in f and f.endswith('.xml')]

        if not sheet_files:
            print("Warning: No sheet XML found in OMR file")
            return note_positions

        with zip_ref.open(sheet_files[0]) as xml_file:
            tree = ET.parse(xml_file)
            root = tree.getroot()

            # Find all head notes with their coordinates and pitch
            # Search for <inter shape="NOTEHEAD_*" with bounds and pitch attributes
            for inter in root.findall('.//inter[@shape]'):
                shape = inter.get('shape', '')

                # Look for note heads
                if 'NOTEHEAD' in shape:
                    # Get bounds (contains center position)
                    bounds = inter.find('bounds')
                    if bounds is not None:
                        x = int(bounds.get('x', 0))
                        y = int(bounds.get('y', 0))
                        width = int(bounds.get('w', 0))
                        height = int(bounds.get('h', 0))

                        # Center of note head
                        center_x = x + width // 2
                        center_y = y + height // 2

                        # Get pitch if available
                        pitch_elem = inter.find('.//pitch')
                        if pitch_elem is not None:
                            step = pitch_elem.find('step')
                            octave = pitch_elem.find('octave')
                            alter = pitch_elem.find('alter')

                            if step is not None and octave is not None:
                                step_val = step.text
                                octave_val = int(octave.text)
                                alter_val = int(alter.text) if alter is not None else 0

                                pitch_name = f"{step_val}{octave_val}"
                                if alter_val == 1:
                                    pitch_name = f"{step_val}#{octave_val}"
                                elif alter_val == -1:
                                    pitch_name = f"{step_val}b{octave_val}"

                                # Store position (using ID as key for now)
                                inter_id = inter.get('id')
                                note_positions[inter_id] = {
                                    'x': center_x,
                                    'y': center_y,
                                    'pitch': pitch_name,
                                    'step': step_val,
                                    'octave': octave_val,
                                    'alter': alter_val
                                }

    print(f"Extracted {len(note_positions)} note positions from OMR file")
    return note_positions


if __name__ == "__main__":
    positions = extract_note_positions_from_omr('temp/p1.omr')
    print(f"\nFirst 10 notes:")
    for i, (id, pos) in enumerate(list(positions.items())[:10]):
        print(f"{pos['pitch']:8} at ({pos['x']:4}, {pos['y']:4})")
