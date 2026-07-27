#!/usr/bin/env python3
"""Comprehensive check: find all boundaries that need ICS202606 values added or corrected."""

import json
import re

TTL_FILE = "/Users/wanghongwei/Downloads/chart.ttl"
JSON_FILE = "/Users/wanghongwei/WorkBuddy/2026-06-21-13-21-39/data/boundary_ages.json"

with open(TTL_FILE, "r", encoding="utf-8") as f:
    content = f.read()

# Parse TTL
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
    begin_uncertain = False
    if has_begin:
        begin_match = re.search(r'time:hasBeginning\s*\[\s*(?:skos:note\s+"[^"]*"\s*;\s*)?gtsd1:inMYA\s+([\d.]+)', block)
        if begin_match:
            begin_age = float(begin_match.group(1))
        if 'skos:note "uncertain"' in block and has_begin:
            # Check if uncertain note is in the beginning block
            begin_section = re.search(r'time:hasBeginning\s*\[(.*?)\]', block, re.DOTALL)
            if begin_section and 'uncertain' in begin_section.group(1):
                begin_uncertain = True
    
    end_age = None
    end_uncertain = False
    if has_end:
        end_match = re.search(r'time:hasEnd\s*\[\s*(?:skos:note\s+"[^"]*"\s*;\s*)?gtsd1:inMYA\s+([\d.]+)', block)
        if end_match:
            end_age = float(end_match.group(1))
        if 'skos:note "uncertain"' in block and has_end:
            end_section = re.search(r'time:hasEnd\s*\[(.*?)\]', block, re.DOTALL)
            if end_section and 'uncertain' in end_section.group(1):
                end_uncertain = True
    
    if begin_age is not None or end_age is not None:
        ttl_data[name] = {
            'begin': begin_age, 
            'end': end_age,
            'begin_uncertain': begin_uncertain,
            'end_uncertain': end_uncertain
        }

# Load website data
with open(JSON_FILE, "r", encoding="utf-8") as f:
    web_data = json.load(f)

web_concepts = {}
for b in web_data['boundaries']:
    concept = b['concept']
    btype = b['type']
    if concept not in web_concepts:
        web_concepts[concept] = {}
    web_concepts[concept][btype] = b

# Find all issues
print("=" * 70)
print("COMPREHENSIVE CROSS-CHECK: TTL (ICS202606) vs Website")
print("=" * 70)

# Issue 1: Boundaries with wrong ICS202606 values
print("\n--- Issue 1: Wrong ICS202606 values (need correction) ---")
corrections = []
for ttl_name, ttl_info in sorted(ttl_data.items()):
    wc = web_concepts.get(ttl_name, {})
    
    # Check begin (start)
    if ttl_info['begin'] is not None and 'start' in wc:
        bid = wc['start']['id']
        web_val = web_data['data'].get(bid, {}).get('ICS202606')
        if web_val is not None:
            if abs(float(web_val) - ttl_info['begin']) > 0.001:
                # Check if this is a known acceptable discrepancy
                corrections.append(('start', ttl_name, ttl_info['begin'], float(web_val), 
                                   ttl_info.get('begin_uncertain', False)))
    
    # Check end
    if ttl_info['end'] is not None and 'end' in wc:
        bid = wc['end']['id']
        web_val = web_data['data'].get(bid, {}).get('ICS202606')
        if web_val is not None:
            if abs(float(web_val) - ttl_info['end']) > 0.001:
                corrections.append(('end', ttl_name, ttl_info['end'], float(web_val),
                                   ttl_info.get('end_uncertain', False)))

for btype, name, ttl_val, web_val, uncertain in corrections:
    print(f"  {name}.{btype}: TTL={ttl_val}, Website={web_val}, uncertain={uncertain}")

# Issue 2: TTL has values but website is missing ICS202606
print("\n--- Issue 2: Missing ICS202606 values (TTL has values, website doesn't) ---")
missing = []
for ttl_name, ttl_info in sorted(ttl_data.items()):
    wc = web_concepts.get(ttl_name, {})
    
    # Check begin (start)
    if ttl_info['begin'] is not None:
        if 'start' in wc:
            bid = wc['start']['id']
            web_val = web_data['data'].get(bid, {}).get('ICS202606')
            if web_val is None:
                # Check if this boundary has any ICS version
                bdata = web_data['data'].get(bid, {})
                has_ics = any(k.startswith('ICS') for k in bdata.keys())
                if has_ics:
                    missing.append(('start', ttl_name, ttl_info['begin'], bid, 
                                   ttl_info.get('begin_uncertain', False), has_ics))
        else:
            # No 'start' type boundary in website
            pass
    
    # Check end
    if ttl_info['end'] is not None:
        if 'end' in wc:
            bid = wc['end']['id']
            web_val = web_data['data'].get(bid, {}).get('ICS202606')
            if web_val is None:
                bdata = web_data['data'].get(bid, {})
                has_ics = any(k.startswith('ICS') for k in bdata.keys())
                if has_ics:
                    missing.append(('end', ttl_name, ttl_info['end'], bid,
                                   ttl_info.get('end_uncertain', False), has_ics))

for btype, name, ttl_val, bid, uncertain, has_ics in missing:
    print(f"  {name}.{btype}: TTL={ttl_val} (uncertain={uncertain}), bid={bid}")

# Issue 3: Also check ICS202412 - should it also have these values?
print("\n--- Issue 3: Check if ICS202412 also needs correction for UpperMississippian ---")
um = web_concepts.get("UpperMississippian", {}).get("start")
if um:
    bid = um['id']
    bdata = web_data['data'].get(bid, {})
    print(f"  UpperMississippian.start ICS202412 = {bdata.get('ICS202412')}")
    print(f"  UpperMississippian.start ICS202606 = {bdata.get('ICS202606')}")
    print(f"  Serpukhovian.start ICS202412 = {web_data['data'].get(web_concepts['Serpukhovian']['start']['id'], {}).get('ICS202412')}")
    print(f"  Serpukhovian.start ICS202606 = {web_data['data'].get(web_concepts['Serpukhovian']['start']['id'], {}).get('ICS202606')}")
    print(f"  -> UpperMississippian.start should be 330.3 for both ICS202412 and ICS202606")

# Issue 4: Check Cambrian-Ordovician boundary across website
print("\n--- Issue 4: Cambrian-Ordovician boundary (486.85 vs 485.4) ---")
for name in ["CambrianStage10", "Tremadocian", "Furongian", "Cambrian", "LowerOrdovician", "Ordovician"]:
    wc = web_concepts.get(name, {})
    for btype in ['start', 'end']:
        if btype in wc:
            bid = wc[btype]['id']
            bdata = web_data['data'].get(bid, {})
            ics_vals = {k: v for k, v in bdata.items() if k.startswith('ICS')}
            # Show last few ICS versions
            ics_sorted = sorted(ics_vals.keys())
            recent = ics_sorted[-5:] if len(ics_sorted) > 5 else ics_sorted
            recent_str = ", ".join(f"{k}={v}" for k, v in [(k, ics_vals[k]) for k in recent])
            ttl_key = 'begin' if btype == 'start' else 'end'
            ttl_val = ttl_data.get(name, {}).get(ttl_key)
            print(f"  {name}.{btype}: TTL={ttl_val}, recent website: {recent_str}")

# Summary
print("\n" + "=" * 70)
print("SUMMARY OF NEEDED FIXES")
print("=" * 70)
print(f"\n1. Corrections (wrong values): {len(corrections)}")
for btype, name, ttl_val, web_val, uncertain in corrections:
    action = "REVIEW" if uncertain else "FIX"
    print(f"   [{action}] {name}.{btype}: {web_val} -> {ttl_val}")

print(f"\n2. Missing ICS202606 values: {len(missing)}")
for btype, name, ttl_val, bid, uncertain, has_ics in missing:
    action = "REVIEW" if uncertain else "ADD"
    print(f"   [{action}] {name}.{btype}: add ICS202606={ttl_val} (bid={bid})")

# Also check ICS202412 for the same missing boundaries
print(f"\n3. Also check ICS202412 for missing boundaries:")
for btype, name, ttl_val, bid, uncertain, has_ics in missing:
    bdata = web_data['data'].get(bid, {})
    ics202412 = bdata.get('ICS202412')
    if ics202412 is None and has_ics:
        # Check what the latest ICS version is
        ics_versions = sorted([k for k in bdata.keys() if k.startswith('ICS')])
        latest = ics_versions[-1] if ics_versions else 'none'
        print(f"   {name}.{btype}: ICS202412 missing, latest={latest}={bdata.get(latest)}, TTL={ttl_val}")
    elif ics202412 is not None:
        if abs(float(ics202412) - ttl_val) > 0.001:
            print(f"   {name}.{btype}: ICS202412={ics202412} (differs from TTL={ttl_val})")
