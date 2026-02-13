"""Find parameter ids in a single-object file where the given value appears as a parameter value.

Configuration: set INPUT_FILE and SEARCH_VALUE at top of this file.
"""

INPUT_FILE = 'query.txt'  # файл с одним объектом (в конце может быть ';')
SEARCH_VALUE = 2764       # искомое значение (целое число)

try:
    search_val = int(SEARCH_VALUE)
except ValueError:
    print('SEARCH_VALUE must be an integer')
    raise

# Read input
with open(INPUT_FILE, 'r', encoding='utf-8') as f:
    txt = f.read().strip()

# Expect a single object ending with ';' or without
if txt.endswith(';'):
    txt = txt[:-1]

parts = [p.strip() for p in txt.split(',') if p.strip()]
if not parts:
    print('No parameters found in the input file')
    raise SystemExit(1)

# Convert to ints where possible
try:
    params = list(map(int, parts))
except ValueError:
    print('All parameters must be integers')
    raise

# Iterate in pairs [id, value]
found_ids = []
for i in range(0, len(params) - 1, 2):
    param_id = params[i]
    param_val = params[i + 1]
    if param_val == search_val:
        found_ids.append(param_id)

if found_ids:
    print(f'Found value {search_val} in parameter ids: {found_ids}')
else:
    print(f'Value {search_val} not found in any parameter value')
