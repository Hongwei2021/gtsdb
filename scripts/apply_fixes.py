#!/usr/bin/env python3
"""Apply TTL-verified corrections to boundary_ages.json and inline_data.js."""

import json
import re

JSON_FILE = "/Users/wanghongwei/WorkBuddy/2026-06-21-13-21-39/data/boundary_ages.json"
INLINE_FILE = "/Users/wanghongwei/WorkBuddy/2026-06-21-13-21-39/inline_data.js"

# Load JSON
with open(JSON_FILE, "r", encoding="utf-8") as f:
    web_data = json.load(f)

# Define all changes
# Format: (boundary_id, {version: value, ...})
changes = []

# 1. Fix UpperMississippian||start (330.9 → 330.3)
changes.append(("UpperMississippian||start", {
    "ICS202412": 330.3,
    "ICS202606": 330.3
}))

# 2. Add missing ICS202606 (and ICS202412) values
# Non-uncertain boundaries (defined in TTL)
changes.append(("Calabrian||start", {
    "ICS202412": 1.8,
    "ICS202606": 1.8
}))
changes.append(("Calabrian||end", {
    "ICS202412": 0.774,
    "ICS202606": 0.774
}))
changes.append(("CambrianStage10||end", {
    "ICS202412": 486.85,
    "ICS202606": 486.85
}))

# Uncertain boundaries (marked with skos:note "uncertain" in TTL)
# These are provisional values from the ICS chart
changes.append(("CambrianStage10||start", {
    "ICS202412": 491.0,
    "ICS202606": 491.0
}))
changes.append(("Carnian||start", {
    "ICS202412": 237.0,
    "ICS202606": 237.0
}))
changes.append(("Carnian||end", {
    "ICS202412": 227.3,
    "ICS202606": 227.3
}))
changes.append(("Cryogenian||start", {
    "ICS202412": 720.0,
    "ICS202606": 720.0
}))
changes.append(("Cryogenian||end", {
    "ICS202412": 635.0,
    "ICS202606": 635.0
}))
changes.append(("Ediacaran||start", {
    "ICS202412": 635.0,
    "ICS202606": 635.0
}))
changes.append(("Furongian||start", {
    "ICS202412": 497.0,
    "ICS202606": 497.0
}))
changes.append(("Guzhangian||end", {
    "ICS202412": 497.0,
    "ICS202606": 497.0
}))
changes.append(("Ladinian||end", {
    "ICS202412": 237.0,
    "ICS202606": 237.0
}))
changes.append(("MiddleTriassic||end", {
    "ICS202412": 237.0,
    "ICS202606": 237.0
}))
changes.append(("Norian||start", {
    "ICS202412": 227.3,
    "ICS202606": 227.3
}))
changes.append(("Norian||end", {
    "ICS202412": 205.7,
    "ICS202606": 205.7
}))
changes.append(("Paibian||start", {
    "ICS202412": 497.0,
    "ICS202606": 497.0
}))
changes.append(("Paibian||end", {
    "ICS202412": 494.2,
    "ICS202606": 494.2
}))
changes.append(("Rhaetian||start", {
    "ICS202412": 205.7,
    "ICS202606": 205.7
}))
changes.append(("Terreneuvian||end", {
    "ICS202412": 521.0,
    "ICS202606": 521.0
}))
changes.append(("Tonian||end", {
    "ICS202412": 720.0,
    "ICS202606": 720.0
}))
changes.append(("UpperTriassic||start", {
    "ICS202412": 237.0,
    "ICS202606": 237.0
}))

# Apply changes
print("=== Applying changes to boundary_ages.json ===")
applied = 0
skipped = 0
for bid, version_values in changes:
    if bid not in web_data['data']:
        print(f"  SKIP: {bid} not found in data!")
        skipped += 1
        continue
    
    for version, value in version_values.items():
        old_val = web_data['data'][bid].get(version)
        if old_val is not None and abs(float(old_val) - value) < 0.001:
            # Already correct
            continue
        web_data['data'][bid][version] = value
        print(f"  {bid} [{version}]: {old_val} -> {value}")
        applied += 1

print(f"\nTotal changes applied: {applied}")
print(f"Skipped: {skipped}")

# Count boundaries with ICS202606 after changes
has_ics202606 = sum(1 for b in web_data['boundaries'] if 'ICS202606' in web_data['data'].get(b['id'], {}))
print(f"Boundaries with ICS202606: {has_ics202606} (was 322)")

# Write updated JSON
with open(JSON_FILE, "w", encoding="utf-8") as f:
    json.dump(web_data, f, ensure_ascii=False, indent=2)
print(f"\nUpdated: {JSON_FILE}")

# Now update inline_data.js
print("\n=== Updating inline_data.js ===")
with open(INLINE_FILE, "r", encoding="utf-8") as f:
    inline_content = f.read()

# Extract JSON from inline_data.js
# Format: window.__GTSKG_DATA__ = {...};
json_match = re.search(r'window\.__GTSKG_DATA__\s*=\s*(\{.*?\});\s*$', inline_content, re.DOTALL)
if json_match:
    inline_data = json.loads(json_match.group(1))
    
    # Apply same changes
    inline_applied = 0
    for bid, version_values in changes:
        if bid not in inline_data['data']:
            print(f"  SKIP: {bid} not found in inline data!")
            continue
        
        for version, value in version_values.items():
            old_val = inline_data['data'][bid].get(version)
            if old_val is not None and abs(float(old_val) - value) < 0.001:
                continue
            inline_data['data'][bid][version] = value
            print(f"  {bid} [{version}]: {old_val} -> {value}")
            inline_applied += 1
    
    print(f"\nTotal inline changes: {inline_applied}")
    
    # Write back
    new_inline = f"window.__GTSKG_DATA__ = {json.dumps(inline_data, ensure_ascii=False, indent=2)};\n"
    with open(INLINE_FILE, "w", encoding="utf-8") as f:
        f.write(new_inline)
    print(f"Updated: {INLINE_FILE}")
else:
    print("ERROR: Could not extract JSON from inline_data.js!")

print("\n=== Done! ===")
