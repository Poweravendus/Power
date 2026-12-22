import re
def hours(scheme):
    s = str(scheme or '').replace('\n', ' ').replace(',', '')
    m = re.search(r'(\d+(?:\.\d+)?)\s*MW\s*/\s*(\d+(?:\.\d+)?)\s*(MWh|GWh)', s, re.I)
    if m:
        mw = float(m.group(1)); e = float(m.group(2)) * (1000 if m.group(3).lower() == 'gwh' else 1)
        if mw > 0 and 0.5 <= e / mw <= 10: return e / mw
    m = re.search(r'(\d+(?:\.\d+)?)\s*\*\s*(\d+(?:\.\d+)?)\s*h', s, re.I)
    if m: return float(m.group(2))
    m = re.search(r'(\d+(?:\.\d+)?)\s*(?:-|\s)?\s*(?:hours?|hrs?|hr|h)\b', s, re.I)
    if m and 0.5 <= float(m.group(1)) <= 10: return float(m.group(1))
    return None
