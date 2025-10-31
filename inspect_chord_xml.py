"""
Inspect the XML structure of head-chord elements
"""
import zipfile
import xml.etree.ElementTree as ET

omr_file = 'temp/simplified.omr'

with zipfile.ZipFile(omr_file, 'r') as zip_ref:
    sheet_files = [f for f in zip_ref.namelist() if 'sheet#' in f and f.endswith('.xml')]

    with zip_ref.open(sheet_files[0]) as xml_file:
        root = ET.parse(xml_file).getroot()

        # Get first head-chord and print its full XML structure
        head_chord = root.find('.//head-chord')

        if head_chord is not None:
            print("=" * 80)
            print("FULL XML STRUCTURE OF FIRST head-chord ELEMENT")
            print("=" * 80)
            print(ET.tostring(head_chord, encoding='unicode'))
            print("=" * 80)

        # Also check if there are 'note' elements elsewhere
        print("\n\nSearching for <note> elements anywhere in XML...")
        all_notes = root.findall('.//note')
        print(f"Found {len(all_notes)} <note> elements total")

        if all_notes:
            print("\nFirst note element structure:")
            print(ET.tostring(all_notes[0], encoding='unicode'))
