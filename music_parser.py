"""
MusicXML Parser Module
Uses music21 to extract note information from MusicXML files
"""

from music21 import converter, note, chord, stream
from dataclasses import dataclass
from typing import List, Optional
import xml.etree.ElementTree as ET


@dataclass
class NoteInfo:
    """Container for note information"""
    pitch_name: str      # e.g., 'C', 'F#', 'Bb'
    octave: int          # Scientific octave number
    step: str            # Note letter without accidental (C, D, E, F, G, A, B)
    alter: int           # -1 for flat, 0 for natural, 1 for sharp
    x_position: float    # Horizontal position in tenths
    y_position: float    # Vertical position in tenths
    measure_number: int  # Which measure the note is in
    staff: int = 1       # Which staff (1 or 2 for piano)
    is_chord_member: bool = False  # Part of a simultaneous chord
    chord_index: int = 0  # Position in chord (0=bottom note)
    chord_height: int = 0  # Height of the chord/note in pixels (from OMR)
    chord_top_y: int = 0  # Top Y position of the chord/note in pixels (from OMR)


class MusicXMLParser:
    """Parse MusicXML files and extract note information"""

    def __init__(self, musicxml_file, omr_file=None):
        self.musicxml_file = musicxml_file
        self.omr_file = omr_file or musicxml_file.replace('.mxl', '.omr').replace('.xml', '.omr')
        self.score = None
        self.notes = []
        self.xml_root = None
        self.page_width_tenths = None
        self.page_height_tenths = None
        self._layout_map = {}  # Maps (measure_num, note_index, staff) to (x, y)
        self._omr_positions = {}  # Maps note info to exact pixel coordinates from .omr
        self._system_info = {}  # Maps measure_num to (system_y_offset, system_x_start)

    def parse(self):
        """Parse the MusicXML file and extract all notes"""
        print(f"Parsing MusicXML: {self.musicxml_file}")

        try:
            # First, parse raw XML to get layout coordinates
            self._parse_raw_xml()

            # Parse .omr file to get exact pixel positions
            self._parse_omr_file()

            # Load the score with music21
            self.score = converter.parse(self.musicxml_file)

            # Extract notes from all parts
            self.notes = self._extract_notes()

            print(f"Extracted {len(self.notes)} notes from score")
            return self.notes

        except Exception as e:
            raise RuntimeError(f"Error parsing MusicXML: {str(e)}")

    def _parse_raw_xml(self):
        """Parse raw XML to extract layout coordinates"""
        import zipfile
        import os

        # Handle .mxl (compressed) or .xml (uncompressed)
        if self.musicxml_file.endswith('.mxl'):
            # Extract XML from compressed file
            with zipfile.ZipFile(self.musicxml_file, 'r') as zip_ref:
                # Find the main XML file
                xml_files = [f for f in zip_ref.namelist() if f.endswith('.xml') and 'META-INF' not in f]
                if xml_files:
                    with zip_ref.open(xml_files[0]) as xml_file:
                        self.xml_root = ET.parse(xml_file).getroot()
        else:
            # Direct XML file
            self.xml_root = ET.parse(self.musicxml_file).getroot()

        # Extract page dimensions
        ns = {'': 'http://www.musicxml.org/xsd/MusicXML'}  # MusicXML namespace
        # Try with namespace first, then without
        page_layout = self.xml_root.find('.//page-layout', ns) or self.xml_root.find('.//page-layout')

        if page_layout is not None:
            page_height = page_layout.find('page-height', ns) or page_layout.find('page-height')
            page_width = page_layout.find('page-width', ns) or page_layout.find('page-width')

            if page_height is not None and page_width is not None:
                self.page_height_tenths = float(page_height.text)
                self.page_width_tenths = float(page_width.text)
                print(f"Page dimensions: {self.page_width_tenths} x {self.page_height_tenths} tenths")

        # Build layout map for notes
        self._build_layout_map()

    def _parse_omr_file(self):
        """Parse Audiveris .omr file to get exact pixel coordinates"""
        import zipfile
        import os

        if not os.path.exists(self.omr_file):
            print(f"Warning: OMR file not found: {self.omr_file}")
            return

        try:
            with zipfile.ZipFile(self.omr_file, 'r') as zip_ref:
                # Find sheet XML file
                sheet_files = [f for f in zip_ref.namelist() if 'sheet#' in f and f.endswith('.xml')]

                if not sheet_files:
                    print("Warning: No sheet XML found in OMR file")
                    return

                with zip_ref.open(sheet_files[0]) as xml_file:
                    omr_root = ET.parse(xml_file).getroot()

                    # Find all head-chord elements (detected note heads)
                    head_chords = omr_root.findall('.//head-chord')

                    print(f"\nFound {len(head_chords)} head-chord elements in OMR")

                    for chord_elem in head_chords:
                        # Get bounds
                        bounds = chord_elem.find('bounds')
                        if bounds is None:
                            continue

                        x = int(bounds.get('x', 0))
                        y = int(bounds.get('y', 0))
                        w = int(bounds.get('w', 0))
                        h = int(bounds.get('h', 0))

                        # Calculate center
                        center_x = x + w // 2
                        center_y = y + h // 2

                        # Get staff number
                        staff = int(chord_elem.get('staff', 1))

                        # Store position with bounds info: (center_x, center_y, top_y, height)
                        # We'll match these by staff and x-position order later
                        if staff not in self._omr_positions:
                            self._omr_positions[staff] = []

                        self._omr_positions[staff].append({
                            'center_x': center_x,
                            'center_y': center_y,
                            'top_y': y,
                            'height': h,
                            'bounds': (x, y, w, h)
                        })

                    # Separate into actual staves based on Y position
                    # Calculate dynamic threshold based on actual Y positions
                    all_y_positions = []
                    for staff in self._omr_positions:
                        for chord_data in self._omr_positions[staff]:
                            all_y_positions.append(chord_data['center_y'])

                    if len(all_y_positions) >= 2:
                        # Sort Y positions and find the largest gap (between staves)
                        all_y_positions.sort()
                        max_gap = 0
                        threshold_y = all_y_positions[len(all_y_positions) // 2]  # Default to median

                        for i in range(len(all_y_positions) - 1):
                            gap = all_y_positions[i + 1] - all_y_positions[i]
                            if gap > max_gap:
                                max_gap = gap
                                threshold_y = (all_y_positions[i] + all_y_positions[i + 1]) / 2

                        print(f"  Dynamic Y threshold for staff separation: {threshold_y:.1f}px")
                    else:
                        threshold_y = 300  # Fallback

                    treble_chords = []
                    bass_chords = []

                    for staff in self._omr_positions:
                        for chord_data in self._omr_positions[staff]:
                            if chord_data['center_y'] < threshold_y:
                                treble_chords.append(chord_data)
                            else:
                                bass_chords.append(chord_data)

                    # Sort by X position
                    treble_chords.sort(key=lambda p: p['center_x'])
                    bass_chords.sort(key=lambda p: p['center_x'])

                    # Replace with separated staves
                    self._omr_positions = {
                        1: treble_chords,
                        2: bass_chords
                    }


                    total = sum(len(positions) for positions in self._omr_positions.values())
                    print(f"Extracted {total} note positions from OMR file")
                    print(f"  Staff 1 (treble): {len(self._omr_positions[1])} chords")
                    print(f"  Staff 2 (bass): {len(self._omr_positions[2])} chords")

        except Exception as e:
            print(f"Warning: Could not parse OMR file: {e}")

    def _build_layout_map(self):
        """Build a map of note positions from raw XML"""
        # Track current system position
        current_system_x_start = 0
        current_system_y_offset = 0
        cumulative_x_in_system = 0

        # Find all measures and notes
        for part in self.xml_root.findall('.//part'):

            for measure in part.findall('.//measure'):
                measure_num = measure.get('number')
                if not measure_num:
                    continue
                measure_num = int(measure_num)
                measure_width = float(measure.get('width', 0))

                # Check for system break (new line/row)
                print_elem = measure.find('print')
                if print_elem is not None:
                    # New system detected - reset X and get Y offset
                    system_layout = print_elem.find('system-layout')
                    if system_layout is not None:
                        # Get left margin for new system
                        margins = system_layout.find('system-margins')
                        if margins is not None:
                            lm = margins.find('left-margin')
                            if lm is not None:
                                current_system_x_start = float(lm.text)

                        # Get top-system-distance (Y offset for this system)
                        top_dist = system_layout.find('top-system-distance')
                        if top_dist is not None:
                            current_system_y_offset = float(top_dist.text)

                    # Reset X accumulation for new system
                    cumulative_x_in_system = 0

                    # Store system info for this measure
                    self._system_info[measure_num] = (current_system_y_offset, current_system_x_start)

                # Track note index per staff
                note_indices = {}  # {staff_num: note_index}

                for note_elem in measure.findall('.//note'):
                    # Skip if it's a rest
                    if note_elem.find('rest') is not None:
                        continue

                    # Get staff number
                    staff_elem = note_elem.find('staff')
                    staff_num = int(staff_elem.text) if staff_elem is not None else 1

                    # Check if this is a chord note (shares position with previous note)
                    is_chord_note = note_elem.find('chord') is not None

                    if staff_num not in note_indices:
                        note_indices[staff_num] = 0

                    if is_chord_note and note_indices[staff_num] > 0:
                        note_indices[staff_num] -= 1  # Reuse same index for chord

                    note_index = note_indices[staff_num]

                    # Get default-x (relative to measure start)
                    default_x = note_elem.get('default-x')

                    if default_x:
                        # Calculate absolute X position within current system
                        x_abs = current_system_x_start + cumulative_x_in_system + float(default_x)

                        # Store in map with system Y offset
                        key = (measure_num, note_index, staff_num)
                        self._layout_map[key] = (x_abs, current_system_y_offset)

                    if not is_chord_note:
                        note_indices[staff_num] += 1

                # Move to next measure (add width for next measure in same system)
                cumulative_x_in_system += measure_width

    def _extract_notes(self):
        """Extract all notes from the score"""
        notes_list = []
        note_counter = {}  # Track note index per measure per staff
        omr_chord_counter = {1: 0, 2: 0}  # Track OMR chord index per staff (global across all measures)

        # Iterate through all parts (instruments/voices)
        for part in self.score.parts:
            # Iterate through all measures
            for measure in part.getElementsByClass(stream.Measure):
                measure_number = measure.number

                # Get all notes and chords in this measure
                for element in measure.flatten().notesAndRests:
                    if isinstance(element, note.Note):
                        # Get staff number - infer from pitch if not set correctly
                        staff_num = getattr(element, 'staff', 1) or 1

                        # Infer staff from pitch (MusicXML may have incorrect staff assignments)
                        # Bass clef (staff 2): octave <= 2
                        # Treble clef (staff 1): octave >= 3
                        if element.pitch.octave <= 2:
                            staff_num = 2  # Bass clef
                        elif element.pitch.octave >= 3:
                            staff_num = 1  # Treble clef

                        # Get note index for this measure/staff
                        key = (measure_number, staff_num)
                        note_idx = note_counter.get(key, 0)
                        note_counter[key] = note_idx + 1

                        # Single note
                        note_info = self._create_note_info(
                            element,
                            measure_number,
                            note_idx,
                            staff_num,
                            omr_chord_idx=omr_chord_counter[staff_num]
                        )
                        notes_list.append(note_info)

                        # Increment OMR chord counter for this staff
                        omr_chord_counter[staff_num] += 1

                    elif isinstance(element, chord.Chord):
                        # Chord - multiple simultaneous notes
                        staff_num = getattr(element, 'staff', 1) or 1

                        # Infer staff from chord's lowest pitch
                        pitches = sorted(element.pitches, key=lambda p: p.ps)
                        lowest_octave = pitches[0].octave if pitches else 3

                        if lowest_octave <= 2:
                            staff_num = 2  # Bass clef
                        elif lowest_octave >= 3:
                            staff_num = 1  # Treble clef

                        key = (measure_number, staff_num)
                        note_idx = note_counter.get(key, 0)
                        note_counter[key] = note_idx + 1

                        chord_notes = self._extract_chord_notes(
                            element,
                            measure_number,
                            note_idx,
                            staff_num,
                            omr_chord_idx=omr_chord_counter[staff_num]
                        )
                        notes_list.extend(chord_notes)

                        # Increment OMR chord counter for this staff
                        omr_chord_counter[staff_num] += 1

        # Add placeholder notes for any remaining OMR positions that weren't matched
        for staff_num in [1, 2]:
            if staff_num in self._omr_positions:
                total_omr_chords = len(self._omr_positions[staff_num])
                extracted_chords = omr_chord_counter[staff_num]

                if extracted_chords < total_omr_chords:
                    missing_count = total_omr_chords - extracted_chords
                    print(f"Warning: Staff {staff_num} has {missing_count} OMR positions without matching notes")
                    print(f"  Creating '?' placeholders for OMR chords {extracted_chords}-{total_omr_chords-1}")

                    # Create placeholder notes for missing positions
                    for omr_idx in range(extracted_chords, total_omr_chords):
                        omr_data = self._omr_positions[staff_num][omr_idx]

                        # Create a placeholder NoteInfo with '?' as the pitch name
                        placeholder = NoteInfo(
                            pitch_name='?',
                            octave=0,
                            step='?',
                            alter=0,
                            x_position=float(omr_data['center_x']),
                            y_position=float(omr_data['center_y']),
                            measure_number=999,  # Unknown measure
                            staff=staff_num,
                            is_chord_member=False,
                            chord_index=0,
                            chord_height=omr_data['height'],
                            chord_top_y=omr_data['top_y']
                        )
                        notes_list.append(placeholder)
                        print(f"  Placeholder '?' at OMR chord {omr_idx}: ({omr_data['center_x']}, {omr_data['center_y']})")

        return notes_list

    def _create_note_info(self, n, measure_number, note_idx, staff_num,
                          is_chord=False, chord_idx=0, omr_chord_idx=0):
        """Create NoteInfo object from music21 note"""

        # Get pitch information
        pitch = n.pitch

        # Default values
        x_pos = None
        y_pos = None
        chord_height = 0
        chord_top_y = 0

        # Try to get exact pixel position from OMR file using sequential index
        if staff_num in self._omr_positions and omr_chord_idx < len(self._omr_positions[staff_num]):
            # Use exact pixel coordinates from Audiveris
            omr_data = self._omr_positions[staff_num][omr_chord_idx]
            x_pos = omr_data['center_x']
            y_pos = omr_data['center_y']
            chord_height = omr_data['height']
            chord_top_y = omr_data['top_y']

            print(f"  Note {pitch.name}{pitch.octave} (Staff {staff_num}): OMR chord {omr_chord_idx} at ({x_pos}, {y_pos}), height={chord_height}px")
        else:
            # Fallback to MusicXML layout
            layout_key = (measure_number, note_idx, staff_num)
            x_pos, system_y = self._layout_map.get(layout_key, (None, None))

            y_from_pitch = self._calculate_y_from_pitch(pitch, staff_num)
            if system_y is not None:
                y_pos = system_y + y_from_pitch
            else:
                y_pos = y_from_pitch

            if x_pos is None:
                x_pos = measure_number * 100 + note_idx * 20

            print(f"  Note {pitch.name}{pitch.octave} (Staff {staff_num}): Fallback position ({x_pos}, {y_pos})")

        return NoteInfo(
            pitch_name=pitch.name,           # e.g., 'C#', 'Bb'
            octave=pitch.octave,             # e.g., 4 for middle C
            step=pitch.step,                 # e.g., 'C', 'D', 'E'
            alter=pitch.alter or 0,          # -1, 0, or 1
            x_position=float(x_pos),         # X position in pixels
            y_position=float(y_pos),         # Y position in pixels
            measure_number=measure_number,
            staff=staff_num,
            is_chord_member=is_chord,
            chord_index=chord_idx,
            chord_height=chord_height,       # Height in pixels
            chord_top_y=chord_top_y          # Top Y in pixels
        )

    def _calculate_y_from_pitch(self, pitch, staff_num):
        """
        Calculate Y position offset from staff based on pitch
        This returns relative Y, which will be added to system Y offset

        Args:
            pitch: music21 pitch object with .ps (pitch space) attribute
            staff_num: which staff (1=treble, 2=bass)

        Returns:
            Y offset in tenths relative to staff position
        """
        ps = pitch.ps  # Pitch space: C4 = 60

        # Staff spacing: each line/space is about 10 tenths
        # Treble clef middle line (B4, ps=71)
        # Bass clef middle line (D3, ps=50)

        if staff_num == 1:  # Treble clef
            # Use B4 (ps=71) as reference (middle line of treble staff)
            reference_ps = 71
            reference_y = 20  # Middle line of staff (relative to staff top)
        else:  # Bass clef (staff 2)
            # Use D3 (ps=50) as reference (middle line of bass staff)
            reference_ps = 50
            reference_y = 80  # Middle line of bass staff (with staff distance)

        # Each semitone is approximately 1.67 tenths
        tenths_per_semitone = 1.67

        # Calculate Y offset from reference
        # Lower pitch = higher Y (further down)
        y_offset = (reference_ps - ps) * tenths_per_semitone

        return reference_y + y_offset

    def _extract_chord_notes(self, c, measure_number, note_idx, staff_num, omr_chord_idx=0):
        """Extract all notes from a chord"""
        chord_notes = []

        # Sort notes by pitch (bottom to top)
        sorted_notes = sorted(c.pitches, key=lambda p: p.ps)

        for idx, pitch in enumerate(sorted_notes):
            # Create a temporary note object for each pitch
            temp_note = note.Note(pitch)
            note_info = self._create_note_info(
                temp_note,
                measure_number,
                note_idx,
                staff_num,
                is_chord=True,
                chord_idx=idx,
                omr_chord_idx=omr_chord_idx
            )
            chord_notes.append(note_info)

        return chord_notes

    def get_page_dimensions(self):
        """Get page dimensions in tenths"""
        return self.page_width_tenths, self.page_height_tenths

    def get_notes(self):
        """Get the list of extracted notes"""
        return self.notes

    def get_score_info(self):
        """Get general information about the score"""
        if not self.score:
            return None

        info = {
            'title': self.score.metadata.title if self.score.metadata else 'Unknown',
            'composer': self.score.metadata.composer if self.score.metadata else 'Unknown',
            'parts': len(self.score.parts),
            'measures': len(self.score.parts[0].getElementsByClass(stream.Measure)) if self.score.parts else 0
        }

        return info


def test_parser(musicxml_file):
    """Test function for the parser"""
    parser = MusicXMLParser(musicxml_file)
    notes = parser.parse()

    print("\n=== Score Info ===")
    info = parser.get_score_info()
    for key, value in info.items():
        print(f"{key}: {value}")

    print(f"\n=== First 10 Notes ===")
    for note in notes[:10]:
        print(f"{note.pitch_name}{note.octave} (measure {note.measure_number})")


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        test_parser(sys.argv[1])
    else:
        print("Usage: python music_parser.py <musicxml_file>")
