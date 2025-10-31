"""
Extract note positions from Audiveris .omr file
Steps 1 & 2: Parse .omr and find detected note positions
"""
import zipfile
import xml.etree.ElementTree as ET

omr_file = 'temp/simplified.omr'

print("=" * 80)
print("STEP 1: Parsing .omr file")
print("=" * 80)

with zipfile.ZipFile(omr_file, 'r') as zip_ref:
    # Find sheet XML
    sheet_files = [f for f in zip_ref.namelist() if 'sheet#' in f and f.endswith('.xml')]

    if not sheet_files:
        print("ERROR: No sheet XML found in .omr file")
        exit(1)

    print(f"Found sheet XML: {sheet_files[0]}\n")

    with zip_ref.open(sheet_files[0]) as xml_file:
        root = ET.parse(xml_file).getroot()

        print("=" * 80)
        print("STEP 2: Finding detected note positions")
        print("=" * 80)

        # Strategy 1: Look for 'inter' elements (interpretations)
        print("\n[Strategy 1] Looking for <inter> elements...")
        inters = root.findall('.//inter')
        print(f"Found {len(inters)} inter elements")

        if inters:
            print("\nFirst 3 inter elements:")
            for i, inter in enumerate(inters[:3]):
                print(f"  {i+1}. shape={inter.get('shape')}, id={inter.get('id')}")
                # Show all attributes
                for key, val in inter.attrib.items():
                    print(f"      {key}={val}")

        # Strategy 2: Look for elements with 'bounds' (bounding boxes)
        print("\n[Strategy 2] Looking for elements with 'bounds' attribute...")
        count = 0
        for elem in root.iter():
            bounds = elem.find('bounds')
            if bounds is not None:
                x = bounds.get('x')
                y = bounds.get('y')
                w = bounds.get('w')
                h = bounds.get('h')

                if count < 5:
                    print(f"  {count+1}. <{elem.tag}> at bounds=({x}, {y}, {w}, {h})")
                    # Check for pitch info
                    step = elem.find('.//step')
                    octave = elem.find('.//octave')
                    if step is not None and octave is not None:
                        print(f"       -> Note: {step.text}{octave.text}")
                count += 1

        print(f"\nTotal elements with bounds: {count}")

        # Strategy 3: Look for 'glyph' elements
        print("\n[Strategy 3] Looking for <glyph> elements...")
        glyphs = root.findall('.//glyph')
        print(f"Found {len(glyphs)} glyph elements")

        if glyphs:
            print("\nFirst 3 glyphs:")
            for i, glyph in enumerate(glyphs[:3]):
                print(f"  {i+1}. id={glyph.get('id')}")
                bounds = glyph.find('bounds')
                if bounds is not None:
                    print(f"      bounds=({bounds.get('x')}, {bounds.get('y')}, {bounds.get('w')}, {bounds.get('h')})")

        # Strategy 4: Look for 'head-chord' elements (note heads)
        print("\n[Strategy 4] Looking for note head elements...")
        heads = root.findall('.//head-chord')
        print(f"Found {len(heads)} head-chord elements")

        # Strategy 5: Look for any element with 'center'
        print("\n[Strategy 5] Looking for elements with <center> child...")
        count = 0
        for elem in root.iter():
            center = elem.find('center')
            if center is not None:
                x = center.get('x')
                y = center.get('y')
                if count < 5:
                    print(f"  {count+1}. <{elem.tag}> has center=({x}, {y})")
                    print(f"       attributes: {elem.attrib}")
                count += 1

        print(f"\nTotal elements with center: {count}")

        print("\n" + "=" * 80)
        print("ANALYSIS COMPLETE")
        print("=" * 80)
