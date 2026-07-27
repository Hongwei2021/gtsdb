#!/usr/bin/env python3
"""Check UpperMississippian across all versions and check missing ICS202606 boundaries against TTL."""

import json
import re

TTL_FILE = "/Users/wanghongwei/Downloads/chart.ttl"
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

# 1. Check UpperMississippian across all ICS versions
print("=== UpperMississippian.start across ALL versions ===")
um = web_concepts.get("UpperMississippian", {}).get("start")
if um:
    bid = um['id']
    bdata = web_data['data'].get(bid, {})
    ics_versions = sorted([k for k in bdata.keys() if k.startswith('ICS')])
    for v in ics_versions:
        print(f"  {v}: {bdata[v]}")

print("\n=== Serpukhovian.start across ALL versions ===")
sp = web_concepts.get("Serpukhovian", {}).get("start")
if sp:
    bid = sp['id']
    bdata = web_data['data'].get(bid, {})
    ics_versions = sorted([k for k in bdata.keys() if k.startswith('ICS')])
    for v in ics_versions:
        print(f"  {v}: {bdata[v]}")

# 2. Parse TTL and check if any of the 33 "missing" boundaries have TTL values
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

# Check the 33 missing boundaries
missing_names = [
    ("MiddleCambrian", "end"),
    ("MiddleTriassic", "end"),
    ("UpperTriassic", "start"),
    ("Ladinian", "end"),
    ("Carnian", "start"),
    ("Carnian", "end"),
    ("Norian", "start"),
    ("Norian", "end"),
    ("Rhaetian", "start"),
    ("Tonian", "end"),
    ("Cryogenian", "start"),
    ("Furongian", "start"),
    ("Paibian", "start"),
    ("Paibian", "end"),
    ("Ediacaran", "start"),
    ("Guzhangian", "end"),
    ("Calabrian", "start"),
    ("Calabrian", "end"),
    ("CambrianSeries3", "end"),
    ("CambrianStage10", "end"),
    ("MiddlePleistocene", "start"),
    ("MiddlePleistocene", "end"),
    ("LowerPleistocene", "start"),
    ("LowerPleistocene", "end"),
]

print("\n=== TTL values for boundaries missing ICS202606 in website ===")
for name, btype in missing_names:
    ttl_key = 'begin' if btype == 'start' else 'end'
    ttl_val = ttl_data.get(name, {}).get(ttl_key)
    
    # Find website concept
    wc = web_concepts.get(name, {})
    if not wc:
        # Try variations
        for variant in [name, name.replace("Lower", "Lower_"), name.replace("Upper", "Upper_"),
                        name.replace("Middle", "Middle_")]:
            if variant in web_concepts:
                wc = web_concepts[variant]
                break
    
    web_bid = wc.get(btype, {}).get('id') if wc else None
    web_latest = None
    if web_bid:
        bdata = web_data['data'].get(web_bid, {})
        ics_versions = sorted([k for k in bdata.keys() if k.startswith('ICS')])
        if ics_versions:
            web_latest = f"{ics_versions[-1]}={bdata[ics_versions[-1]]}"
    
    print(f"  {name}.{btype}: TTL={ttl_val}, Website latest={web_latest}")

# 3. Also check Aquitanian across all versions for the 23.03/23.04 issue
print("\n=== Aquitanian.start across ALL versions ===")
aq = web_concepts.get("Aquitanian", {}).get("start")
if aq:
    bid = aq['id']
    bdata = web_data['data'].get(bid, {})
    ics_versions = sorted([k for k in bdata.keys() if k.startswith('ICS')])
    for v in ics_versions:
        print(f"  {v}: {bdata[v]}")

print("\n=== Neogene.start across ALL versions ===")
ng = web_concepts.get("Neogene", {}).get("start")
if ng:
    bid = ng['id']
    bdata = web_data['data'].get(bid, {})
    ics_versions = sorted([k for k in bdata.keys() if k.startswith('ICS')])
    for v in ics_versions:
        print(f"  {v}: {bdata[v]}")
