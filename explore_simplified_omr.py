"""
Explore simplified.omr structure to find note positions
"""
import zipfile
import xml.etree.ElementTree as ET

omr_file = 'temp/simplified.omr'

with zipfile.ZipFile(omr_file, 'r') as zip_ref:
    # List all files
    print("Files in simplified.omr:")
    for name in zip_ref.namelist():
        print(f"  {name}")

    # Find sheet XML
    sheet_files = [f for f in zip_ref.namelist() if 'sheet#' in f and f.endswith('.xml')]

    if sheet_files:
        print(f"\nParsing: {sheet_files[0]}")
        with zip_ref.open(sheet_files[0]) as xml_file:
            root = ET.parse(xml_file).getroot()

            print("\nSearching for note elements with position data...")
            count = 0

            # Find all inter elements (note heads) with center positions
            for inter in root.findall('.//inter'):
                shape = inter.get('shape')
                if shape and 'HEAD' in shape.upper():
                    # Get center position
                    center = inter.find('center')
                    if center is not None:
                        x = center.get('x')
                        y = center.get('y')

                        # Get pitch info from related note
                        note_ref = inter.find('.//note')
                        if note_ref is not None:
                            step = note_ref.find('step')
                            octave = note_ref.find('octave')
                            alter = note_ref.find('alter')

                            if step is not None and octave is not None:
                                alter_val = alter.text if alter is not None else "0"
                                print(f"{count+1}. {step.text}{octave.text} (alter={alter_val})")
                                print(f"   Center: ({x}, {y})")
                                count += 1

            if count == 0:
                print("\nNo HEAD inters found. Let me try another approach...")
                print("\nSearching for all 'center' elements:")
                for elem in root.iter():
                    if elem.tag == 'center':
                        x = elem.get('x')
                        y = elem.get('y')
                        parent = elem.find('..')
                        if parent is not None:
                            print(f"Found center ({x}, {y}) in parent: {parent.tag}")
                            if count < 5:
                                # Show more context
                                print(f"  Parent attribs: {parent.attrib}")
                        count += 1
                        if count > 20:
                            break

            print(f"\nTotal elements with position data found: {count}")
