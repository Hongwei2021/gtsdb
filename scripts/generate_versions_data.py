#!/usr/bin/env python3
"""Generate VERSIONS_DATA and VERSIONS_SUMMARY entries for ICS202412 and ICS202606."""

import json
import re

JSON_FILE = "/Users/wanghongwei/WorkBuddy/2026-06-21-13-21-39/data/boundary_ages.json"
HTML_FILE = "/Users/wanghongwei/WorkBuddy/2026-06-21-13-21-39/index.html"

# Load boundary data
with open(JSON_FILE, "r", encoding="utf-8") as f:
    web_data = json.load(f)

# Build concept lookup: concept -> {start: boundary, end: boundary, level: str}
concepts = {}
for b in web_data['boundaries']:
    concept = b['concept']
    btype = b['type']
    level = b.get('level', '')
    if concept not in concepts:
        concepts[concept] = {'level': level}
    concepts[concept][btype] = b
    # Update level if not set
    if not concepts[concept].get('level') and level:
        concepts[concept]['level'] = level

# Level mapping: normalize level names
def normalize_level(level):
    """Normalize level names to match VERSIONS_DATA format."""
    if not level:
        return ''
    level = level.strip()
    # Map common variations
    level_map = {
        'Super-Eon': 'Super-Eon',
        'Eon': 'Eon',
        'Era': 'Era',
        'Period': 'Period',
        'Epoch': 'Epoch',
        'SubEpoch': 'Subepoch',
        'Subepoch': 'Subepoch',
        'Age': 'Age',
        'Sub-Age': 'Sub-Age',
    }
    return level_map.get(level, level)

# Generate VERSIONS_DATA for a given version
def generate_version_data(version_id):
    """Generate VERSIONS_DATA entries for a specific version."""
    entries = []
    for concept, info in sorted(concepts.items()):
        start_b = info.get('start')
        end_b = info.get('end')
        
        if not start_b and not end_b:
            continue
        
        start_age = None
        end_age = None
        
        if start_b:
            start_age = web_data['data'].get(start_b['id'], {}).get(version_id)
        if end_b:
            end_age = web_data['data'].get(end_b['id'], {}).get(version_id)
        
        # Skip if neither is available
        if start_age is None and end_age is None:
            continue
        
        # If only one is available, try to infer the other
        if start_age is None and end_age is not None:
            # Try to find from adjacent concept
            continue  # Skip for now
        if end_age is None and start_age is not None:
            # Some concepts (like the youngest) have end=0
            continue  # Skip for now
        
        if start_age is None or end_age is None:
            continue
        
        start_age = float(start_age)
        end_age = float(end_age)
        duration = round(start_age - end_age, 4)
        
        level = normalize_level(info.get('level', ''))
        
        entry = {
            'n': concept,
            'l': level,
            'p': 'HistoryOfEarth',
            's': start_age,
            'e': end_age,
            'd': duration
        }
        entries.append(entry)
    
    return entries

# Generate for ICS202412 and ICS202606
for version_id in ['ICS202412', 'ICS202606']:
    entries = generate_version_data(version_id)
    levels = sorted(set(e['l'] for e in entries if e['l']))
    max_age = max((e['s'] for e in entries), default=0)
    min_age = min((e['e'] for e in entries), default=0)
    
    print(f"\n{version_id}: {len(entries)} entries")
    print(f"  Levels: {levels}")
    print(f"  Age range: {max_age} - {min_age}")
    
    # Show first 3 and last 3
    for e in entries[:3]:
        print(f"  {e}")
    print("  ...")
    for e in entries[-3:]:
        print(f"  {e}")

# Now update index.html
print("\n=== Updating index.html ===")

with open(HTML_FILE, "r", encoding="utf-8") as f:
    html_content = f.read()

# Extract VERSIONS_DATA
m = re.search(r'(var VERSIONS_DATA\s*=\s*)(\{.*?\})(;\s*\n)', html_content, re.DOTALL)
if not m:
    print("ERROR: Could not find VERSIONS_DATA in index.html")
    exit(1)

versions_data = json.loads(m.group(2))
print(f"VERSIONS_DATA currently has {len(versions_data)} versions")

# Add ICS202412 and ICS202606
for version_id in ['ICS202412', 'ICS202606']:
    entries = generate_version_data(version_id)
    if entries:
        versions_data[version_id] = entries
        print(f"  Added {version_id}: {len(entries)} entries")

# Extract VERSIONS_SUMMARY
m2 = re.search(r'(var VERSIONS_SUMMARY\s*=\s*)(\[.*?\])(;\s*\n)', html_content, re.DOTALL)
if not m2:
    print("ERROR: Could not find VERSIONS_SUMMARY in index.html")
    exit(1)

versions_summary = json.loads(m2.group(2))
print(f"VERSIONS_SUMMARY currently has {len(versions_summary)} versions")

# Add ICS202412 and ICS202606 to summary
for version_id in ['ICS202412', 'ICS202606']:
    entries = generate_version_data(version_id)
    if entries:
        levels = sorted(set(e['l'] for e in entries if e['l']))
        max_age = max((e['s'] for e in entries), default=0)
        min_age = min((e['e'] for e in entries), default=0)
        
        # Check if already exists
        existing = [s for s in versions_summary if s['version'] == version_id]
        if existing:
            # Update
            for s in versions_summary:
                if s['version'] == version_id:
                    s['count'] = len(entries)
                    s['levels'] = levels
                    s['max_age'] = max_age
                    s['min_age'] = min_age
            print(f"  Updated {version_id} in summary")
        else:
            # Add new
            versions_summary.append({
                'version': version_id,
                'count': len(entries),
                'levels': levels,
                'max_age': max_age,
                'min_age': min_age
            })
            print(f"  Added {version_id} to summary: {len(entries)} entries, levels={levels}")

print(f"VERSIONS_SUMMARY now has {len(versions_summary)} versions")

# Write back
new_versions_data = json.dumps(versions_data, ensure_ascii=False)
new_versions_summary = json.dumps(versions_summary, ensure_ascii=False)

# Replace in HTML
html_content = html_content[:m.start()] + m.group(1) + new_versions_data + m.group(3) + html_content[m.end():]

# Re-extract for summary (positions may have shifted)
m2_new = re.search(r'(var VERSIONS_SUMMARY\s*=\s*)(\[.*?\])(;\s*\n)', html_content, re.DOTALL)
if m2_new:
    html_content = html_content[:m2_new.start()] + m2_new.group(1) + new_versions_summary + m2_new.group(3) + html_content[m2_new.end():]

with open(HTML_FILE, "w", encoding="utf-8") as f:
    f.write(html_content)

print(f"\nUpdated: {HTML_FILE}")
print("Done!")
