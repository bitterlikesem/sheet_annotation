"""
Explore OMR XML structure
"""
import xml.etree.ElementTree as ET

tree = ET.parse('temp/sheet#1/sheet#1.xml')
root = tree.getroot()

# Find all elements with bounds and step/octave
print("Searching for note elements with bounds and pitch...")
count = 0
for elem in root.iter():
    # Check for step (pitch) child
    step = elem.find('.//step')
    if step is not None:
        octave = elem.find('.//octave')
        alter = elem.find('.//alter')
        bounds = elem.find('.//bounds')

        if bounds is not None and count < 10:
            x = bounds.get('x')
            y = bounds.get('y')
            w = bounds.get('w')
            h = bounds.get('h')

            # Calculate center
            center_x = int(x) + int(w) // 2
            center_y = int(y) + int(h) // 2

            alter_val = alter.text if alter is not None else "0"
            octave_val = octave.text if octave is not None else "?"

            print(f"{count+1}. {step.text}{octave_val} (alter={alter_val})")
            print(f"   Bounds: ({x}, {y}, {w}, {h})")
            print(f"   Center: ({center_x}, {center_y})")
            print()
            count += 1

print(f"Total: Found {count} notes with bounds and pitch")
