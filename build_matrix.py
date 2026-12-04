"""Проверяет матрицу «риск - контроль - тест - свидетельство» и формирует отчет.

Проверки целостности:
1. У каждого риска есть контроль, процедура теста и файл свидетельства.
2. Файл свидетельства существует и содержит столько записей, сколько указано в выборке.
3. Число отклонений в свидетельстве равно exceptions_count, а результат в матрице
   согласуется с числом отклонений.
Результат: matrix_report.md (сводка по областям и список исключений).
"""
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).parent
REQUIRED = ["risk", "control", "control_type", "test_procedure", "evidence_file", "sample", "result"]


def load_matrix(path=ROOT / "matrix.csv"):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def read_evidence(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def validate(rows, root=ROOT):
    problems = []
    for r in rows:
        for field in REQUIRED:
            if not r[field].strip():
                problems.append(f"{r['id']}: пустое поле {field}")
        ev = root / r["evidence_file"]
        if not ev.exists():
            problems.append(f"{r['id']}: нет файла {r['evidence_file']}")
            continue
        data = read_evidence(ev)
        if len(data) != int(r["sample_size"]):
            problems.append(f"{r['id']}: в свидетельстве {len(data)} записей, в выборке {r['sample_size']}")
        found = sum(1 for d in data if d["exception"] == "yes")
        if found != int(r["exceptions_count"]):
            problems.append(f"{r['id']}: отклонений в свидетельстве {found}, в матрице {r['exceptions_count']}")
        if (found > 0) != (r["result"] == "Исключение"):
            problems.append(f"{r['id']}: результат '{r['result']}' не согласуется с числом отклонений {found}")
        if found > 0 and not r["exception_note"].strip():
            problems.append(f"{r['id']}: для исключения не описана суть отклонения")
    return problems


def summary(rows):
    by_domain = defaultdict(Counter)
    for r in rows:
        by_domain[r["domain"]][r["result"]] += 1
    return by_domain


def render(rows):
    lines = ["# Отчет по матрице контролей", "", "## Сводка по областям", "",
             "| Область | Контролей | Без исключений | Исключений |", "|---|---|---|---|"]
    for domain, c in summary(rows).items():
        total = sum(c.values())
        lines.append(f"| {domain} | {total} | {c['Без исключений']} | {c['Исключение']} |")
    total = len(rows)
    exc = sum(1 for r in rows if r["result"] == "Исключение")
    lines += ["", f"Всего контролей: {total}. С исключениями: {exc}. Доля исключений: {exc / total:.0%}.", "",
              "## Исключения", "",
              "| Риск | Контроль | Что выявлено | Отклонений | Свидетельство |", "|---|---|---|---|---|"]
    for r in rows:
        if r["result"] == "Исключение":
            lines.append(f"| {r['id']} {r['risk']} | {r['control']} | {r['exception_note']} | "
                         f"{r['exceptions_count']} из {r['sample_size']} | {r['evidence_file']} |")
    return "\n".join(lines) + "\n"


def main():
    rows = load_matrix()
    problems = validate(rows)
    if problems:
        print("Найдены нарушения целостности:")
        for p in problems:
            print(" -", p)
        return 1
    (ROOT / "matrix_report.md").write_text(render(rows), encoding="utf-8")
    print(f"Матрица проверена: {len(rows)} строк. Отчет: matrix_report.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
