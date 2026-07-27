#!/usr/bin/env python3
"""Parse ICS TTL chart file and cross-check with website boundary_ages.json."""

import re
import json

TTL_FILE = "/Users/wanghongwei/Downloads/chart.ttl"
JSON_FILE = "/Users/wanghongwei/WorkBuddy/2026-06-21-13-21-39/data/boundary_ages.json"

with open(TTL_FILE, "r", encoding="utf-8") as f:
    content = f.read()

# Parse each concept block
blocks = re.split(r'\n(?=gtsd1:\w+\s*\n)', content)

ttl_data = {}
changes = []

for block in blocks:
    name_match = re.match(r'gtsd1:(\w+)', block)
    if not name_match:
        continue
    name = name_match.group(1)
    
    if name == 'inMYA':
        continue
    
    has_begin = 'time:hasBeginning' in block
    has_end = 'time:hasEnd' in block
    
    if not has_begin and not has_end:
        continue
    
    begin_age = None
    if has_begin:
        begin_match = re.search(r'time:hasBeginning\s*\[\s*gtsd1:inMYA\s+([\d.]+)', block)
        if begin_match:
            begin_age = float(begin_match.group(1))
    
    end_age = None
    if has_end:
        end_match = re.search(r'time:hasEnd\s*\[\s*gtsd1:inMYA\s+([\d.]+)', block)
        if end_match:
            end_age = float(end_match.group(1))
    
    change_note = None
    change_match = re.search(r'skos:changeNote\s+"([^"]+)"', block)
    if change_match:
        change_note = change_match.group(1)
    
    rank = None
    rank_match = re.search(r'gts:rank\s+rank:(\w+)', block)
    if rank_match:
        rank = rank_match.group(1)
    
    broader = None
    broader_match = re.search(r'skos:broader\s+gtsd1:(\w+)', block)
    if broader_match:
        broader = broader_match.group(1)
    
    if begin_age is not None or end_age is not None:
        ttl_data[name] = {
            'begin': begin_age,
            'end': end_age,
            'rank': rank,
            'broader': broader,
            'changeNote': change_note
        }
        if change_note:
            changes.append((name, change_note, begin_age, end_age))

print(f"Total concepts with ages in TTL: {len(ttl_data)}")
print(f"\n=== Change notes (2026-06 changes) ===")
for name, note, begin, end in changes:
    print(f"  {name}: {note}  (begin={begin}, end={end})")

# Load website data
with open(JSON_FILE, "r", encoding="utf-8") as f:
    web_data = json.load(f)

# Build lookup: concept name -> {type: boundary_id}
web_concepts = {}
for b in web_data['boundaries']:
    concept = b['concept']
    btype = b['type']
    if concept not in web_concepts:
        web_concepts[concept] = {}
    web_concepts[concept][btype] = b

print(f"\nWebsite has {len(web_data['boundaries'])} boundaries, {len(web_concepts)} unique concepts")
print(f"Website has {len(web_data['versions'])} versions")

# Compare: for each TTL concept, find corresponding website concept
# Website "start" type = TTL "hasBeginning" (begin age)
# Website "end" type = TTL "hasEnd" (end age)

print("\n=== Cross-checking TTL begin ages vs website ICS202606 ===")
mismatches_begin = []
matches_begin = 0
not_found_begin = []

for ttl_name, ttl_info in sorted(ttl_data.items()):
    ttl_begin = ttl_info['begin']
    if ttl_begin is None:
        continue
    
    # Find in website - try exact match first, then case-insensitive
    web_concept = None
    if ttl_name in web_concepts:
        web_concept = web_concepts[ttl_name]
    else:
        # Try case-insensitive
        for wc_name, wc_data in web_concepts.items():
            if wc_name.lower() == ttl_name.lower():
                web_concept = wc_data
                break
    
    if web_concept is None or 'start' not in web_concept:
        not_found_begin.append(ttl_name)
        continue
    
    web_bid = web_concept['start']['id']
    web_age = web_data['data'].get(web_bid, {}).get('ICS202606')
    
    if web_age is None:
        not_found_begin.append(f"{ttl_name} (no ICS202606)")
        continue
    
    if abs(float(web_age) - ttl_begin) > 0.001:
        mismatches_begin.append((ttl_name, ttl_begin, float(web_age), ttl_info.get('changeNote')))
    else:
        matches_begin += 1

print(f"  Begin age matches: {matches_begin}")
print(f"  Begin age mismatches: {len(mismatches_begin)}")
print(f"  Not found: {len(not_found_begin)}")

if mismatches_begin:
    print("\n  === BEGIN AGE MISMATCHES ===")
    for name, ttl_val, web_val, note in mismatches_begin:
        print(f"    {name}: TTL={ttl_val}, Website={web_val}, note={note}")

# Also check end ages
print("\n=== Cross-checking TTL end ages vs website ICS202606 ===")
mismatches_end = []
matches_end = 0
not_found_end = []

for ttl_name, ttl_info in sorted(ttl_data.items()):
    ttl_end = ttl_info['end']
    if ttl_end is None:
        continue
    
    web_concept = None
    if ttl_name in web_concepts:
        web_concept = web_concepts[ttl_name]
    else:
        for wc_name, wc_data in web_concepts.items():
            if wc_name.lower() == ttl_name.lower():
                web_concept = wc_data
                break
    
    if web_concept is None or 'end' not in web_concept:
        not_found_end.append(ttl_name)
        continue
    
    web_bid = web_concept['end']['id']
    web_age = web_data['data'].get(web_bid, {}).get('ICS202606')
    
    if web_age is None:
        not_found_end.append(f"{ttl_name} (no ICS202606)")
        continue
    
    if abs(float(web_age) - ttl_end) > 0.001:
        mismatches_end.append((ttl_name, ttl_end, float(web_age), ttl_info.get('changeNote')))
    else:
        matches_end += 1

print(f"  End age matches: {matches_end}")
print(f"  End age mismatches: {len(mismatches_end)}")
print(f"  Not found: {len(not_found_end)}")

if mismatches_end:
    print("\n  === END AGE MISMATCHES ===")
    for name, ttl_val, web_val, note in mismatches_end:
        print(f"    {name}: TTL={ttl_val}, Website={web_val}, note={note}")

# Check for boundaries that have ICS202606 but might be wrong
# Specifically check the 13 changes noted in conversation history
print("\n=== Verifying specific 2026-06 changes ===")
specific_checks = [
    ("Anisian", "begin", 247.0),
    ("Capitanian", "end", 259.857),
    ("Induan", "end", 250.8),
    ("Olenekian", "begin", 250.8),
    ("Olenekian", "end", 247.0),
    ("Wuchiapingian", "begin", 259.857),
    ("Lopingian", "begin", 259.857),
    ("Guadalupian", "end", 259.857),
    ("MiddleTriassic", "begin", 247.0),
    ("LowerTriassic", "end", 247.0),
]

for name, age_type, expected in specific_checks:
    ttl_info = ttl_data.get(name)
    if ttl_info is None:
        print(f"  {name}: NOT IN TTL")
        continue
    
    ttl_val = ttl_info.get(age_type)
    
    # Find in website
    web_concept = web_concepts.get(name)
    if web_concept is None:
        # Try case-insensitive
        for wc_name, wc_data in web_concepts.items():
            if wc_name.lower() == name.lower():
                web_concept = wc_data
                break
    
    web_val = None
    if web_concept and age_type in web_concept:
        web_bid = web_concept[age_type]['id']
        web_val = web_data['data'].get(web_bid, {}).get('ICS202606')
    
    status = "OK" if (ttl_val is not None and web_val is not None and abs(float(web_val) - ttl_val) < 0.001) else "MISMATCH"
    print(f"  {name}.{age_type}: TTL={ttl_val}, Website={web_val}, Expected={expected} [{status}]")

# Also check Neogene/Chattian boundary (23.03 -> 23.04)
print("\n=== Checking Neogene boundary (23.03 vs 23.04) ===")
for name in ["Neogene", "Chattian", "Miocene", "Paleogene", "Oligocene"]:
    ttl_info = ttl_data.get(name)
    if ttl_info:
        web_concept = web_concepts.get(name)
        if web_concept is None:
            for wc_name, wc_data in web_concepts.items():
                if wc_name.lower() == name.lower():
                    web_concept = wc_data
                    break
        
        if web_concept:
            for btype in ['start', 'end']:
                if btype in web_concept:
                    web_bid = web_concept[btype]['id']
                    web_val = web_data['data'].get(web_bid, {}).get('ICS202606')
                    ttl_val = ttl_info.get(btype if btype == 'start' else 'end' if btype == 'end' else None)
                    ttl_key = 'begin' if btype == 'start' else 'end'
                    ttl_val = ttl_info.get(ttl_key)
                    print(f"  {name}.{btype}: TTL={ttl_val}, Website={web_val}")
