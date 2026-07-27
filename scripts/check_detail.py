#!/usr/bin/env python3
"""Detailed cross-check of specific discrepancies."""

import json

JSON_FILE = "/Users/wanghongwei/WorkBuddy/2026-06-21-13-21-39/data/boundary_ages.json"

with open(JSON_FILE, "r", encoding="utf-8") as f:
    web_data = json.load(f)

# Build lookup
web_concepts = {}
for b in web_data['boundaries']:
    concept = b['concept']
    btype = b['type']
    if concept not in web_concepts:
        web_concepts[concept] = {}
    web_concepts[concept][btype] = b

# 1. Check the 3 mismatches in detail
print("=== Mismatch 1: Aquitanian begin (TTL=23.03, Website=23.04) ===")
for name in ["Aquitanian", "Neogene", "Miocene", "Chattian", "Paleogene", "Oligocene"]:
    wc = web_concepts.get(name, {})
    for btype in ['start', 'end']:
        if btype in wc:
            bid = wc[btype]['id']
            vals = {}
            for v in ['ICS202412', 'ICS202606']:
                vals[v] = web_data['data'].get(bid, {}).get(v)
            print(f"  {name}.{btype}: ICS202412={vals['ICS202412']}, ICS202606={vals['ICS202606']}")

print("\n=== Mismatch 2: UpperMississippian begin (TTL=330.3, Website=330.9) ===")
for name in ["UpperMississippian", "Serpukhovian", "MiddleMississippian", "Mississippian", "Pennsylvanian"]:
    wc = web_concepts.get(name, {})
    for btype in ['start', 'end']:
        if btype in wc:
            bid = wc[btype]['id']
            vals = {}
            for v in ['ICS202412', 'ICS202606']:
                vals[v] = web_data['data'].get(bid, {}).get(v)
            print(f"  {name}.{btype}: ICS202412={vals['ICS202412']}, ICS202606={vals['ICS202606']}")

print("\n=== Mismatch 3: Ludlow end (TTL=419.62, Website=422.7) ===")
for name in ["Ludlow", "Ludfordian", "Gorstian", "Pridoli", "Silurian", "Devonian", "Lochkovian"]:
    wc = web_concepts.get(name, {})
    for btype in ['start', 'end']:
        if btype in wc:
            bid = wc[btype]['id']
            vals = {}
            for v in ['ICS202412', 'ICS202606']:
                vals[v] = web_data['data'].get(bid, {}).get(v)
            print(f"  {name}.{btype}: ICS202412={vals['ICS202412']}, ICS202606={vals['ICS202606']}")

# 2. Check the "not found" concepts - specifically the ones with changeNotes
print("\n=== Checking changeNote boundaries in website ===")
change_names = ["Anisian", "Capitanian", "Induan", "Olenekian", "Wuchiapingian", 
                "Lopingian", "LowerTriassic", "MiddleTriassic", "Guadalupian"]
for name in change_names:
    wc = web_concepts.get(name)
    if wc is None:
        # Try variations
        for variant in [name, name.replace("Lower", "Lower_"), name.replace("Upper", "Upper_"),
                        name.replace("Middle", "Middle_"), name.replace("Triassic", " Triassic"),
                        name.replace("Lower", "Lower "), name.replace("Upper", "Upper "),
                        name.replace("Middle", "Middle ")]:
            if variant in web_concepts:
                wc = web_concepts[variant]
                print(f"  {name} -> found as '{variant}'")
                break
        if wc is None:
            print(f"  {name}: NOT FOUND in website concepts")
            # Search for partial matches
            matches = [k for k in web_concepts.keys() if name.lower() in k.lower()]
            if matches:
                print(f"    Partial matches: {matches}")
            continue
    
    for btype in ['start', 'end']:
        if btype in wc:
            bid = wc[btype]['id']
            ics202606 = web_data['data'].get(bid, {}).get('ICS202606')
            ics202412 = web_data['data'].get(bid, {}).get('ICS202412')
            print(f"  {name}.{btype}: ICS202412={ics202412}, ICS202606={ics202606}")
        else:
            print(f"  {name}.{btype}: type '{btype}' not in concept")

# 3. Check which begin concept was "not found"
print("\n=== Checking which concepts are in TTL but not in website ===")
import re
TTL_FILE = "/Users/wanghongwei/Downloads/chart.ttl"
with open(TTL_FILE, "r", encoding="utf-8") as f:
    content = f.read()
blocks = re.split(r'\n(?=gtsd1:\w+\s*\n)', content)
ttl_data = {}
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
    if begin_age is not None or end_age is not None:
        ttl_data[name] = {'begin': begin_age, 'end': end_age}

for ttl_name in sorted(ttl_data.keys()):
    found = False
    if ttl_name in web_concepts:
        found = True
    else:
        for wc_name in web_concepts:
            if wc_name.lower() == ttl_name.lower():
                found = True
                break
    if not found:
        begin = ttl_data[ttl_name]['begin']
        end = ttl_data[ttl_name]['end']
        print(f"  {ttl_name}: begin={begin}, end={end}")

# 4. Count boundaries with ICS202606 data
has_ics202606 = 0
no_ics202606 = 0
for b in web_data['boundaries']:
    bid = b['id']
    if 'ICS202606' in web_data['data'].get(bid, {}):
        has_ics202606 += 1
    else:
        no_ics202606 += 1

print(f"\n=== ICS202606 coverage ===")
print(f"  Boundaries with ICS202606: {has_ics202606}")
print(f"  Boundaries without ICS202606: {no_ics202606}")
print(f"  Total: {has_ics202606 + no_ics202606}")

# 5. Check all ICS-version boundaries that DON'T have ICS202606
# These should be historical/non-ICS boundaries
print("\n=== ICS-version boundaries missing ICS202606 ===")
ics_missing = []
for b in web_data['boundaries']:
    bid = b['id']
    bdata = web_data['data'].get(bid, {})
    if 'ICS202606' not in bdata:
        # Check if it has other ICS versions
        has_ics = any(k.startswith('ICS') for k in bdata.keys())
        if has_ics:
            ics_missing.append((b['concept'], b['type'], b['id']))
            
print(f"  ICS boundaries missing ICS202606: {len(ics_missing)}")
for concept, btype, bid in ics_missing[:30]:
    # Get latest ICS version
    bdata = web_data['data'].get(bid, {})
    ics_versions = sorted([k for k in bdata.keys() if k.startswith('ICS')])
    latest_ics = ics_versions[-1] if ics_versions else 'none'
    print(f"    {concept} ({btype}): latest ICS version = {latest_ics} = {bdata.get(latest_ics)}")
