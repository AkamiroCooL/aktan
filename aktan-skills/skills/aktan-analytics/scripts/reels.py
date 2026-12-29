"""Compare saves per 1000 reached accounts within observation cohorts."""
import argparse
import csv
import json
import statistics
from collections import Counter, defaultdict

FIELDS = ['ID', 'Дней после публикации', 'Продвижение', 'Охват', 'Сохранения']


def analyze(path):
    with open(path, encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream, delimiter=';')
        missing = set(FIELDS) - set(reader.fieldnames or [])
        if missing:
            raise ValueError('Нет колонок: ' + ', '.join(sorted(missing)))
        rows = [[(r.get(k) or '').strip() for k in FIELDS] for r in reader]
    counts = Counter(r[0] for r in rows)
    groups = defaultdict(list)
    excluded = []
    for i, (key, age, promo, reach, saves) in enumerate(rows, 2):
        try:
            if not key or not promo:
                raise ValueError('нет ID или статуса продвижения')
            if counts[key] > 1:
                raise ValueError('повтор ID')
            if not all(x.isdecimal() for x in (age, reach, saves)) or not int(reach):
                raise ValueError('проверь возраст, охват и сохранения')
            rate = int(saves) * 1000 / int(reach)
            groups[int(age), promo.casefold()].append((key, rate))
        except (ValueError, OverflowError) as error:
            excluded.append([i, key, str(error)])
    result = []
    for (age, promo), items in sorted(groups.items()):
        result.append(dict(days=age, promotion=promo, n=len(items),
                           median=round(statistics.median(x[1] for x in items), 3),
                           per_1000=[[k, round(v, 3)] for k, v in
                                     sorted(items, key=lambda x: -x[1])]))
    return dict(rows=len(rows), excluded=excluded, cohorts=result)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv')
    try:
        print(json.dumps(analyze(parser.parse_args().csv), ensure_ascii=False, indent=2))
    except (ValueError, OSError, csv.Error) as exc:
        parser.error(str(exc))
