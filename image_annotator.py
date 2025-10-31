"""
Image Annotator Module
Handles drawing note names on sheet music images with collision avoidance
"""

from PIL import Image, ImageDraw, ImageFont
import cv2
import numpy as np
import os
from typing import List, Tuple
from music_parser import NoteInfo
from notation_converter import NotationConverter
from color_manager import ColorManager
from config import (
    FONT_SIZE_BASE, FONT_FAMILY, VERTICAL_SPACING,
    HORIZONTAL_OFFSET, TEXT_OFFSET_Y
)


class ImageAnnotator:
    """Annotates sheet music images with note names"""

    def __init__(self, image_path: str, notation_type: str = 'scientific'):
        self.image_path = image_path
        self.notation_type = notation_type
        self.image = None
        self.draw = None
        self.font = None
        self.color_manager = ColorManager()
        self._load_image()
        self._setup_font()

    def _load_image(self):
        """Load the image"""
        try:
            self.image = Image.open(self.image_path).convert('RGB')
            self.draw = ImageDraw.Draw(self.image)
        except Exception as e:
            raise RuntimeError(f"Failed to load image: {str(e)}")

    def _setup_font(self):
        """Setup the font for text rendering"""
        try:
            if FONT_FAMILY and os.path.exists(FONT_FAMILY):
                self.font = ImageFont.truetype(FONT_FAMILY, FONT_SIZE_BASE)
            else:
                # Try to load a default font
                try:
                    self.font = ImageFont.truetype("arial.ttf", FONT_SIZE_BASE)
                except:
                    # Fall back to default PIL font
                    self.font = ImageFont.load_default()
        except Exception as e:
            print(f"Warning: Could not load custom font, using default: {e}")
            self.font = ImageFont.load_default()

    def annotate_notes(self, notes: List[NoteInfo],
                       page_width_tenths: float = None,
                       page_height_tenths: float = None):
        """
        Annotate the image with note names

        Args:
            notes: List of NoteInfo objects
            page_width_tenths: MusicXML page width in tenths
            page_height_tenths: MusicXML page height in tenths

        Returns:
            PIL Image with annotations
        """
        print(f"Annotating {len(notes)} notes...")

        # Calculate scaling factors from tenths to pixels
        if page_width_tenths and page_height_tenths:
            self.scale_x = self.image.width / page_width_tenths
            self.scale_y = self.image.height / page_height_tenths
            print(f"Scaling: {self.scale_x:.3f} x {self.scale_y:.3f} pixels per tenth")
        else:
            # Fallback to 1:1 if no dimensions provided
            self.scale_x = 1.0
            self.scale_y = 1.0
            print("Warning: No page dimensions provided, using 1:1 scaling")

        # Group notes by position to handle chords
        note_groups = self._group_notes_by_position(notes)

        # Annotate each group
        for position, group in note_groups.items():
            self._annotate_note_group(group)

        print("Annotation complete")
        return self.image

    def _estimate_staff_dimensions(self) -> Tuple[int, int]:
        """
        Estimate staff dimensions from the image
        This is a simple heuristic - could be improved with more sophisticated detection
        """
        # Convert to numpy for OpenCV processing
        img_array = np.array(self.image)
        gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)

        # Typical staff height is about 1/8 to 1/10 of image height
        image_height = self.image.height
        estimated_staff_height = image_height // 8
        estimated_staff_top = image_height // 6

        return estimated_staff_height, estimated_staff_top

    def _group_notes_by_position(self, notes: List[NoteInfo]) -> dict:
        """
        Group notes by their x-position to identify chords
        Notes within a small threshold are considered part of the same chord
        """
        groups = {}
        threshold = 0.1  # Threshold for grouping notes (in music21 offsets)

        for note in notes:
            # Round position to group nearby notes
            key = round(note.x_position / threshold) * threshold

            if key not in groups:
                groups[key] = []
            groups[key].append(note)

        # Sort notes within each group by pitch (bottom to top)
        for key in groups:
            groups[key].sort(key=lambda n: n.y_position)

        return groups

    def _annotate_note_group(self, group: List[NoteInfo]):
        """
        Annotate a group of notes (single note or chord)
        Handles collision avoidance for chords
        """
        if len(group) == 1:
            # Single note - simple annotation
            self._draw_note_label(group[0], 0)
        else:
            # Chord - stack labels vertically with spacing
            for idx, note in enumerate(group):
                self._draw_note_label(note, idx)

    def _draw_note_label(self, note: NoteInfo, chord_index: int):
        """
        Draw the label for a single note

        Args:
            note: NoteInfo object
            chord_index: Index in chord (0 for single notes)
        """
        # Convert note to chosen notation
        label = NotationConverter.convert(note, self.notation_type)

        # Get color based on octave and notation type
        color = self.color_manager.get_color_for_note(note.octave, self.notation_type)

        # Calculate position on image using actual MusicXML coordinates
        x, y = self._calculate_pixel_position(note, chord_index)

        # Draw the text
        self.draw.text((x, y), label, fill=color, font=self.font)

    def _calculate_pixel_position(self, note: NoteInfo, chord_index: int) -> Tuple[int, int]:
        """
        Calculate pixel position for note label using OMR data

        Args:
            note: NoteInfo with x_position, y_position, chord_height, chord_top_y in pixels
            chord_index: Index in chord for vertical offset

        Returns:
            (x, y) pixel coordinates
        """
        # Use OMR pixel coordinates directly (no scaling needed)
        x = int(note.x_position)
        y = int(note.y_position)

        # Calculate annotation position
        # Use chord_top_y if available (top of the note/chord bounds)
        if note.chord_top_y > 0:
            # For treble clef (staff 1): position ABOVE
            # For bass clef (staff 2): position BELOW
            if note.staff == 1:
                # Position text above the top of the chord/beam
                # Larger gap to clear beams that connect notes
                if note.chord_height > 60:
                    # Tall chord (with stems/beams) - need more clearance
                    annotation_gap = 30
                else:
                    # Shorter chord - moderate clearance
                    annotation_gap = 25

                y_annotation = note.chord_top_y - annotation_gap
                print(f"    {note.pitch_name}{note.octave} (Staff {note.staff}):")
                print(f"      - Note center: ({x}, {y})")
                print(f"      - Chord height: {note.chord_height}px")
                print(f"      - Chord top Y: {note.chord_top_y}px")
                print(f"      - Annotation Y: {y_annotation}px (gap={annotation_gap}px ABOVE)")
            else:
                # Bass clef: position BELOW the chord
                chord_bottom_y = note.chord_top_y + note.chord_height
                annotation_gap = 25  # Gap below chord

                y_annotation = chord_bottom_y + annotation_gap
                print(f"    {note.pitch_name}{note.octave} (Staff {note.staff}):")
                print(f"      - Note center: ({x}, {y})")
                print(f"      - Chord height: {note.chord_height}px")
                print(f"      - Chord bottom Y: {chord_bottom_y}px")
                print(f"      - Annotation Y: {y_annotation}px (gap={annotation_gap}px BELOW)")

            y = y_annotation
        else:
            # Fallback: use TEXT_OFFSET_Y
            y += TEXT_OFFSET_Y  # TEXT_OFFSET_Y is negative (-30)
            print(f"    {note.pitch_name}{note.octave}: Using fallback offset, annotation at ({x}, {y})")

        # Handle chord spacing - stack labels vertically above
        if chord_index > 0:
            y -= (chord_index * VERTICAL_SPACING)
            print(f"      - Chord member #{chord_index}, adjusted Y: {y}px")

        # Clamp to image bounds
        x = max(0, min(x, self.image.width - 10))
        y = max(10, min(y, self.image.height - 10))

        return x, y

    def save(self, output_path: str):
        """Save the annotated image"""
        try:
            self.image.save(output_path)
            print(f"Annotated image saved to: {output_path}")
        except Exception as e:
            raise RuntimeError(f"Failed to save image: {str(e)}")

    def get_image(self):
        """Get the annotated PIL Image"""
        return self.image


def test_annotator():
    """Test the image annotator"""
    print("Image Annotator module loaded successfully")
    print("Note: Full testing requires a sheet music image and parsed notes")


if __name__ == "__main__":
    test_annotator()
