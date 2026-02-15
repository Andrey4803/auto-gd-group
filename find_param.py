"""Find parameter ids in a single-object file where the given value appears as a parameter value.

Configuration: set INPUT_FILE and SEARCH_VALUE at top of this file.
"""

INPUT_FILE = 'find_param.txt'  # файл с одним объектом (в конце может быть ';')
# SEARCH_VALUE может быть целым или дробным числом — поиск теперь по индексу/значению
SEARCH_VALUE = 24       # искомое значение (число или строка)

# Попытка распарсить искомое значение как int/float, иначе оставляем как строку
def _parse_search_value(v):
    try:
        return int(v)
    except Exception:
        try:
            return float(v)
        except Exception:
            return str(v)

search_val = _parse_search_value(SEARCH_VALUE)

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

# Попробуем конвертировать элементы в int/float, иначе оставим строками
def _parse_token(tok):
    try:
        return int(tok)
    except Exception:
        try:
            return float(tok)
        except Exception:
            return tok

tokens = [_parse_token(p) for p in parts]

# Поиск — возвращаем индексы (0-based) всех вхождений значения
found_indices = [i for i, t in enumerate(tokens) if t == search_val]

if found_indices:
    print(f'Found value {search_val} at indices: {found_indices}')
else:
    print(f'Value {search_val} not found (no matching token)')
