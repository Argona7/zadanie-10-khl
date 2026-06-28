# -*- coding: utf-8 -*-
# Задание №10. Главное (общее) задание.
# Скрипт принимает один из файлов сезона КХЛ (csv/khl_1/...) и выводит
# итоговые таблицы по дивизионам. Должно совпадать с таблицами на www.khl.ru.
#
# Запуск:  python glavnoe_zadanie.py csv/khl_1/khl_2012_13.csv

import sys
import khl_common as kk

# На Windows вывод по умолчанию идёт в системной кодировке (cp1251), из-за чего
# перенаправление в файл (> tablicy.txt) даёт не UTF-8. Принудительно ставим UTF-8,
# чтобы печать и сохранение таблиц были одинаковыми на всех системах.
try:
    sys.stdout.reconfigure(encoding="utf-8")
except (AttributeError, ValueError):
    pass


def napechatat_divizion(nazvanie, konferenciya, komandy_diviziona, tablica):
    """Печатаю таблицу одного дивизиона (только команды из этого дивизиона)."""
    # шапка
    polnoe_imya = {"Запад": "Западная", "Восток": "Восточная"}
    if konferenciya:
        print(f"\n{nazvanie} ({polnoe_imya[konferenciya]} конференция)")
    else:
        print(f"\n{nazvanie}")
    print("-" * 74)
    # столбцы как на khl.ru: И-игры, В-победы, ВО-победы в ОТ, ВБ-победы по буллитам,
    # ПО-поражения в ОТ, ПБ-поражения по буллитам, П-поражения, Ш-шайбы, О-очки
    print(f"{'№':>2} {'Команда':<15} {'И':>3} {'В':>3} {'ВО':>3} {'ВБ':>3} "
          f"{'ПО':>3} {'ПБ':>3} {'П':>3} {'Шайбы':>8} {'О':>4}")

    # оставляю только команды этого дивизиона и сортирую как в КХЛ
    svoi = [k for k in kk.sortirovka_komand(tablica) if k in komandy_diviziona]
    for mesto, komanda in enumerate(svoi, start=1):
        s = tablica[komanda]
        shaiby = f"{s['Ш+']}-{s['Ш-']}"
        print(f"{mesto:>2} {komanda:<15} {s['И']:>3} {s['В']:>3} {s['ВО']:>3} {s['ВБ']:>3} "
              f"{s['ПО']:>3} {s['ПБ']:>3} {s['П']:>3} {shaiby:>8} {s['О']:>4}")


def vyvesti_tablicy_po_divizionam(put_k_failu):
    """Главная функция - читает файл сезона и печатает 4 таблицы дивизионов."""
    sezon = kk.opredelit_sezon(put_k_failu)
    if sezon not in kk.DIVISIONS:
        print(f"Не знаю состав дивизионов для сезона '{sezon}'.")
        print("Поддерживаются файлы khl_1:", ", ".join(kk.DIVISIONS.keys()))
        return

    igry = kk.zagruzit_matchi(put_k_failu)
    tablica = kk.schitat_tablicu(igry)

    print("=" * 74)
    print(f"Итоговые таблицы по дивизионам. Сезон КХЛ {sezon.replace('_', '/')}")
    print(f"Всего сыграно матчей: {len(igry)}")
    print("=" * 74)

    # печатаем каждый дивизион
    for nazvanie, (konferenciya, komandy) in kk.DIVISIONS[sezon].items():
        napechatat_divizion(nazvanie, konferenciya, komandy, tablica)


if __name__ == "__main__":
    # если файл не передали аргументом - беру для примера сезон 2012/13
    if len(sys.argv) > 1:
        fail = sys.argv[1]
    else:
        fail = "csv/khl_1/khl_2012_13.csv"
        print("Файл не указан, беру по умолчанию:", fail, "\n")
    vyvesti_tablicy_po_divizionam(fail)
