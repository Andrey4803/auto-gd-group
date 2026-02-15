# Два исходных тексты
# Настройки (измените значения здесь вместо передачи через CLI)
SOURCE_PARAM_ID = 7  # индекс (0-based) в записи из extract.txt откуда берём значение для вставки в sourse.txt
replace_param = 9999  # параметр замены
OUTPUT_TO_FILE = False  # если True — будет записан файл OUT_FILENAME
OUT_FILENAME = '1_updated.txt'
# Новый параметр: если True — поведение как раньше (берём данные из extract.txt).
# Если False — вместо extract.txt будут браться значения из parametrs_in_turn.txt (просто числа через пробел).
FROM_OBJECT = True
# Когда FROM_OBJECT == False: `parametrs_in_turn.txt` содержит простые числовые значения через пробел.
# Мы просто отсортируем эти значения по возрастанию и назначим их в порядке
# следования объектов из `sourse.txt` (для объектов, у которых есть placeholder replace_param).
import sys
import traceback


def parse_num(token):
    """Parse token into int if possible, otherwise float if possible, otherwise return original string."""
    try:
        return int(token)
    except ValueError:
        try:
            return float(token)
        except ValueError:
            return token

try:
    with open('sourse.txt', 'r', encoding='utf-8') as f:
        text1 = f.read()
except FileNotFoundError:
    print("sourse.txt not found. Please provide sourse.txt in the script folder and try again.")
    sys.exit(1)
if FROM_OBJECT:
    try:
        with open('extract.txt', 'r', encoding='utf-8') as f:
            text2 = f.read()
    except FileNotFoundError:
        print("extract.txt not found. Continuing with empty extract.txt")
        text2 = ""
else:
    # При FROM_OBJECT == False читаем файл parametrs_in_turn.txt, содержащий значения через пробел
    # Эти значения будут использованы для подстановки вместо extract.txt
    try:
        with open('parametrs_in_turn.txt', 'r', encoding='utf-8') as f:
            text3 = f.read()
    except FileNotFoundError:
        print("parametrs_in_turn.txt not found. Aborting.")
        text3 = ""
    # Когда мы не используем extract.txt, гарантируем, что переменная text2 всё равно определена
    text2 = ""


# Разделяем тексты на объекты по символу ';' и убираем пустые записи
objects1 = [o.strip() for o in text1.split(";") if o.strip()] if text1 else []
objects2 = [o.strip() for o in text2.split(";") if o.strip()] if text2 else []

# (SOURCE_PARAM_ID определён вверху файла)


# Создаём словарь для быстрого поиска объектов второго текста по 4-му параметру
# и отдельный словарь для значения параметра с номером SOURCE_PARAM_ID (если есть)
lookup = {}       # ключ = 4-й параметр, значение = список параметров объекта
lookup_param = {}  # ключ = 4-й параметр, значение = значение параметра с id=SOURCE_PARAM_ID или None
replaced_count = 0
matched_count = 0
missing_param8_count = 0
invalid_objects2 = 0
missing_placeholder_count = 0
for obj in objects2:
    # Разбиваем объект на токены и парсим числа (int/float), оставляем строки как есть
    parts = [p.strip() for p in obj.split(",") if p.strip()]
    if not parts:
        continue
    params = [parse_num(p) for p in parts]
    # 4-й параметр находится на индексе 3 (считаем с 0)
    if len(params) > 3:
        key = params[3]
        lookup[key] = params
        # Ранее поиск выполнялся по предыдущему параметру (id==SOURCE_PARAM_ID).
        # Теперь SOURCE_PARAM_ID рассматривается как индекс в списке params (0-based).
        # Сохраняем весь params для дальнейшего индексного доступа.
        lookup_param[key] = None

# Авто-детекция смещения ключей между sourse.txt и extract.txt (если ключи не совпадают напрямую)
keys1 = set()
for o in objects1:
    parts = [p.strip() for p in o.split(",") if p.strip()]
    # Парсим только 4-й параметр (index 3). Ранее весь объект конвертировался в int,
    # что ломалось если в конце присутствовали дробные значения (например 0.001).
    if len(parts) > 3:
        try:
            key4 = int(parts[3])
        except ValueError:
            # если 4-й параметр не целое число — пропускаем
            continue
        keys1.add(key4)
keys2 = set(lookup.keys())
offset = None
if keys1 and keys2:
    # соберём все разности k2 - k1 и найдём наиболее частую
    from collections import Counter
    diffs = Counter()
    for k1 in keys1:
        for k2 in keys2:
            diffs[k2 - k1] += 1
    most_common = diffs.most_common(1)
    if most_common:
        offset_val, cnt = most_common[0]
        # принимаем смещение только если оно покрывает большую часть пар (heuristic)
        if cnt >= max(1, min(len(keys1), len(keys2)) // 2):
            offset = offset_val
            print(f"Auto-detected key offset between sourse.txt and extract.txt: {offset} (count={cnt})")
        else:
            print(f"No clear key offset detected (top candidate {most_common[0]})")
else:
    print("No keys found in one of files for offset detection")

# Если FROM_OBJECT == False — подготовим список значений из parametrs_in_turn.txt
values_from_3 = []
if not FROM_OBJECT:
    # Разделяем по любым пробельным символам и приводим к int, игнорируя некорректные
    for tok in text3.split():
        try:
            values_from_3.append(int(tok))
        except ValueError:
            continue
    print(f"Loaded {len(values_from_3)} numeric values from parametrs_in_turn.txt")

# Короткая сводка по загруженным данным
print(f"Loaded: objects1={len(objects1)}, objects2={len(objects2)}, lookup_entries={len(lookup)}, invalid_objects2={invalid_objects2}")

# Результирующий список объектов первого текста после замены replace_param
updated_objects = []

# Проходим по каждому объекту первого текста
# Если FROM_OBJECT==False: подготовим порядок объектов для присваивания значений
objects1_for_assignment = None
if not FROM_OBJECT:
    # Индексы объектов из objects1, у которых есть плейсхолдер replace_param (в значениях пар)
    idxs_with_placeholder = []
    parsed_objs = []
    for idx, o in enumerate(objects1):
        parts = [p.strip() for p in o.split(",") if p.strip()]
        # parse numbers robustly for sourse.txt objects (ints or floats)
        p = [parse_num(x) for x in parts] if parts else []
        parsed_objs.append(p)
        # проверим, есть ли значение replace_param среди значений (вторых элементов пар)
        has_ph = False
        for i in range(0, len(p) - 1, 2):
            if p[i + 1] == replace_param:
                has_ph = True
                break
        if has_ph:
            idxs_with_placeholder.append(idx)
    # Порядок назначения — порядок следования объектов в `sourse.txt`.
    objects1_for_assignment = idxs_with_placeholder
    # Отсортируем значения из parametrs_in_turn.txt по возрастанию (требование — простые значения через пробел)
    values_from_3.sort()
    # Укажем индекс в списке values_from_3, который будет назначаться следующим
    assign_value_pos = 0

for idx, obj in enumerate(objects1):
    parts1 = [p.strip() for p in obj.split(",") if p.strip()]
    if not parts1:
        # если вдруг пустая строка - пропускаем
        continue
    # Разбираем параметры: используем int/float парсинг, чтобы не падать на дробных значениях
    params1 = [parse_num(p) for p in parts1]
    if len(params1) <= 3:
        # недостаточно параметров для обработки
        updated_objects.append(",".join(map(str, params1)))
        continue
    key = params1[3]  # 4-й параметр для поиска
    value_for_replace_param = None
    # Если FROM_OBJECT == True — старая логика поиска по extract.txt
    if FROM_OBJECT:
        # Попытки поиска соответствующего объекта во extract.txt: прямой ключ, либо с применением смещения, если обнаружено
        found_key = None
        if key in lookup:
            found_key = key
        elif offset is not None and (key + offset) in lookup:
            found_key = key + offset
        elif offset is not None and (key - offset) in lookup:
            found_key = key - offset

        if found_key is not None:
            matched_count += 1
            # Найдём значение для подстановки в replace_param из params второго текста.
            # Стратегия: 1) искать параметр с id==SOURCE_PARAM_ID; 2) fallback на позицию index 7 (8-й элемент);
            # 3) fallback на последний элемент списка параметров.
            params2 = lookup.get(found_key)
            reason = None
            if params2:
                # Новый поворот: PRIMARY — берём значение по индексу SOURCE_PARAM_ID (0-based)
                # Если индекс недопустим или отсутствует — используем прежние fallbacks
                if isinstance(SOURCE_PARAM_ID, int) and 0 <= SOURCE_PARAM_ID < len(params2):
                    value_for_replace_param = params2[SOURCE_PARAM_ID]
                    reason = f'index=={SOURCE_PARAM_ID}'
                # fallback: позиция 7 (8-й элемент)
                if value_for_replace_param is None and len(params2) > 7:
                    value_for_replace_param = params2[7]
                    reason = 'pos7'
                # fallback: последнее значение
                if value_for_replace_param is None and len(params2) > 1:
                    value_for_replace_param = params2[-1]
                    reason = 'last'
            if value_for_replace_param is None:
                missing_param8_count += 1
    else:
        # FROM_OBJECT == False: назначаем значения из values_from_3 в порядке следования объектов
        value_for_replace_param = None
        if objects1_for_assignment is not None and assign_value_pos < len(values_from_3):
            if idx in objects1_for_assignment:
                value_for_replace_param = values_from_3[assign_value_pos]
                assign_value_pos += 1
                matched_count += 1
    # Если нашли значение для подстановки — заменим первый встретившийся placeholder replace_param
    if value_for_replace_param is not None:
        replaced = False
        for i in range(0, len(params1) - 1, 2):
            if params1[i + 1] == replace_param:
                params1[i + 1] = value_for_replace_param
                replaced = True
                break
        if replaced:
            replaced_count += 1
        else:
            # В первом объекте не найдено значения replace_param — учитываем как отдельный кейс
            missing_placeholder_count += 1
    # Преобразуем обратно в строку и добавляем в список
    updated_objects.append(",".join(map(str, params1)))

# Объединяем все объекты в одну строку с ';' как в исходном формате
updated_text1 = ";".join(updated_objects)

# Выводим результат
print(f"Summary: matched_objects={matched_count}, replaced_pairs={replaced_count}, missing_param8_in_2txt={missing_param8_count}")

# Печатаем результат в консоль (по заданию)
print('\n-- Updated text (output) --')
print(updated_text1)
print()
if OUTPUT_TO_FILE:
    try:
        with open(OUT_FILENAME, 'w', encoding='utf-8') as outf:
            outf.write(updated_text1)
        print(f"Wrote updated output to: {OUT_FILENAME}")
    except Exception as e:
        print(f"Failed to write output file: {e}")