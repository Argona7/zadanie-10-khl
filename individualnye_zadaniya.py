# -*- coding: utf-8 -*-
# Задание №10. Индивидуальные задания (6 штук).
# Каждая функция строит свой график/гистограмму через matplotlib.
# Данные читаю тем же модулем khl_common, что и в главном задании.
#
# Чтобы посмотреть все примеры сразу - запустить файл:
#   python individualnye_zadaniya.py

import os
import sys
import matplotlib.pyplot as plt
import khl_common as kk

# На Windows вывод по умолчанию идёт в системной кодировке (cp1251). Принудительно
# ставим UTF-8, чтобы текстовые сообщения печатались одинаково на всех системах.
try:
    sys.stdout.reconfigure(encoding="utf-8")
except (AttributeError, ValueError):
    pass


# Папка, куда складываю картинки (чтобы потом вставить в отчёт)
PAPKA_KARTINOK = "output"


def _sohranit_i_pokazat(imya_faila):
    """Сохраняю текущий график в папку output и показываю на экране."""
    os.makedirs(PAPKA_KARTINOK, exist_ok=True)
    plt.tight_layout()
    plt.savefig(os.path.join(PAPKA_KARTINOK, imya_faila), dpi=110)
    plt.show()
    plt.close()


def _igry_komandy(igry, komanda):
    """
    Достаю все игры одной команды и считаю по каждой то, что нужно для графиков:
    дату, сколько забили/пропустили, и разницу шайб по периодам (с точки зрения команды).
    """
    rezultat = []
    for g in igry:
        if komanda == g["хозяева"]:
            za, protiv = g["голы_хоз"], g["голы_гост"]
            storona = "хоз"
        elif komanda == g["гости"]:
            za, protiv = g["голы_гост"], g["голы_хоз"]
            storona = "гост"
        else:
            continue  # эта команда в матче не участвовала

        # разница по каждому периоду, тоже с точки зрения нашей команды
        raznica_po_periodam = []
        for p in g["периоды"]:
            if p is None:
                raznica_po_periodam.append(0)
            elif storona == "хоз":
                raznica_po_periodam.append(p[0] - p[1])
            else:
                raznica_po_periodam.append(p[1] - p[0])

        rezultat.append({
            "дата": g["дата"],
            "за": za,
            "против": protiv,
            "по_периодам": raznica_po_periodam,
            "победитель": g["победитель"],
            "тип": g["тип"],
        })
    rezultat.sort(key=lambda x: x["дата"])
    return rezultat


def _proverit_komandu(igry, komanda):
    """Если команды нет в файле - подскажу, какие вообще есть, и остановлюсь."""
    est = sorted({g["хозяева"] for g in igry} | {g["гости"] for g in igry})
    if komanda not in est:
        print(f"Команды '{komanda}' нет в этом файле.")
        print("Есть такие:", ", ".join(est))
        return False
    return True


# ---------- Задание 1 ----------
def grafik_raznicy_shaib(fail, komanda):
    """1. График разницы забитых и пропущенных шайб командой по датам."""
    igry = kk.zagruzit_matchi(fail)
    if not _proverit_komandu(igry, komanda):
        return
    moi = _igry_komandy(igry, komanda)

    daty = [x["дата"] for x in moi]
    raznica = [x["за"] - x["против"] for x in moi]  # за матч: забили минус пропустили

    plt.figure(figsize=(12, 5))
    plt.plot(daty, raznica, marker="o", color="tab:blue")
    plt.axhline(0, color="gray", linewidth=1)  # ноль - чтобы видеть плюс/минус
    plt.title(f"Разница забитых и пропущенных шайб - {komanda}")
    plt.xlabel("Дата")
    plt.ylabel("Забито - пропущено за матч")
    plt.grid(True, alpha=0.3)
    _sohranit_i_pokazat("zad1_raznica_shaib.png")


# ---------- Задание 2 ----------
def gistogramma_ochkov(fail):
    """2. Гистограмма набранных командами очков."""
    igry = kk.zagruzit_matchi(fail)
    tablica = kk.schitat_tablicu(igry)
    komandy = kk.sortirovka_komand(tablica)        # от лидера к аутсайдеру
    ochki = [tablica[k]["О"] for k in komandy]

    plt.figure(figsize=(13, 6))
    plt.bar(komandy, ochki, color="tab:green")
    plt.title("Набранные командами очки за сезон")
    plt.xlabel("Команда")
    plt.ylabel("Очки")
    plt.xticks(rotation=75)
    plt.grid(True, axis="y", alpha=0.3)
    _sohranit_i_pokazat("zad2_ochki.png")


# ---------- Задание 3 ----------
def grafik_nabora_ochkov(fail, komanda):
    """3. График набора очков командой по датам (накопительно)."""
    igry = kk.zagruzit_matchi(fail)
    if not _proverit_komandu(igry, komanda):
        return
    moi = _igry_komandy(igry, komanda)

    # начисляю очки за каждый матч и складываю по нарастающей
    daty = []
    nakoplenie = []
    vsego = 0
    for x in moi:
        if x["победитель"] == komanda:
            vsego += 3 if x["тип"] == "ОВ" else 2     # победа в ОВ - 3, в ОТ/буллитах - 2
        else:
            vsego += 1 if x["тип"] in ("ОТ", "Б") else 0  # проигрыш в ОТ/буллитах - 1 очко
        daty.append(x["дата"])
        nakoplenie.append(vsego)

    plt.figure(figsize=(12, 5))
    plt.plot(daty, nakoplenie, marker=".", color="tab:red")
    plt.title(f"Набор очков по ходу сезона - {komanda}")
    plt.xlabel("Дата")
    plt.ylabel("Очков всего")
    plt.grid(True, alpha=0.3)
    _sohranit_i_pokazat("zad3_nabor_ochkov.png")


# ---------- Задание 4 ----------
def gistogramma_zabroshennyh(fail):
    """4. Гистограмма общего количества заброшенных командами шайб."""
    igry = kk.zagruzit_matchi(fail)
    tablica = kk.schitat_tablicu(igry)
    # сортирую команды по числу заброшенных шайб (от большего к меньшему)
    komandy = sorted(tablica.keys(), key=lambda k: -tablica[k]["Ш+"])
    zabrosheno = [tablica[k]["Ш+"] for k in komandy]

    plt.figure(figsize=(13, 6))
    plt.bar(komandy, zabrosheno, color="tab:orange")
    plt.title("Всего заброшено шайб за сезон")
    plt.xlabel("Команда")
    plt.ylabel("Заброшено шайб")
    plt.xticks(rotation=75)
    plt.grid(True, axis="y", alpha=0.3)
    _sohranit_i_pokazat("zad4_zabrosheno.png")


# ---------- Задание 5 ----------
def gistogramma_raznicy_v_periode(fail, nomer_perioda, komanda):
    """
    5. Гистограмма разницы забитых и пропущенных шайб в заданном периоде
       командой по датам. Период - 1, 2 или 3.
    """
    if nomer_perioda not in (1, 2, 3):
        print("Период должен быть 1, 2 или 3.")
        return
    igry = kk.zagruzit_matchi(fail)
    if not _proverit_komandu(igry, komanda):
        return
    moi = _igry_komandy(igry, komanda)

    # берём разницу только нужного периода (индексы 0,1,2)
    daty = [x["дата"].strftime("%d.%m") for x in moi]
    raznica = [x["по_периодам"][nomer_perioda - 1] for x in moi]
    # красим положительные столбики зелёным, отрицательные красным - так нагляднее
    cveta = ["tab:green" if r >= 0 else "tab:red" for r in raznica]

    plt.figure(figsize=(14, 6))
    plt.bar(daty, raznica, color=cveta)
    plt.axhline(0, color="black", linewidth=0.8)
    plt.title(f"{komanda}: разница шайб в {nomer_perioda}-м периоде по матчам")
    plt.xlabel("Дата матча")
    plt.ylabel("Забито - пропущено в периоде")
    plt.xticks(rotation=90, fontsize=7)
    plt.grid(True, axis="y", alpha=0.3)
    _sohranit_i_pokazat("zad5_raznica_v_periode.png")


# ---------- Задание 6 ----------
def gistogramma_procent_overtaimov(fail):
    """
    6. Гистограмма с процентом выигранных командами овертаймов.
       Считаю овертаймом любой матч, который не закончился в основное время
       (то есть ОТ или буллиты). Процент = победы / все такие матчи * 100.
    """
    igry = kk.zagruzit_matchi(fail)
    tablica = kk.schitat_tablicu(igry)

    komandy = []
    procenty = []
    for k in sorted(tablica.keys()):
        s = tablica[k]
        vyigrali = s["ВО"] + s["ВБ"]
        vsego_ot = vyigrali + s["ПО"] + s["ПБ"]
        if vsego_ot == 0:
            procent = 0
        else:
            procent = vyigrali / vsego_ot * 100
        komandy.append(k)
        procenty.append(procent)

    # отсортирую по проценту, чтобы лидеры были слева
    poryadok = sorted(range(len(komandy)), key=lambda i: -procenty[i])
    komandy = [komandy[i] for i in poryadok]
    procenty = [procenty[i] for i in poryadok]

    plt.figure(figsize=(13, 6))
    plt.bar(komandy, procenty, color="tab:purple")
    plt.title("Процент выигранных овертаймов (ОТ + буллиты)")
    plt.xlabel("Команда")
    plt.ylabel("Процент побед, %")
    plt.xticks(rotation=75)
    plt.grid(True, axis="y", alpha=0.3)
    _sohranit_i_pokazat("zad6_procent_ot.png")


if __name__ == "__main__":
    # для примера прогоняю все 6 функций на сезоне 2012/13
    # (можно поменять файл и команду на любые свои)
    fail = sys.argv[1] if len(sys.argv) > 1 else "csv/khl_1/khl_2012_13.csv"
    komanda = "СКА"

    print("Строю графики для файла:", fail, "| команда:", komanda)
    grafik_raznicy_shaib(fail, komanda)                 # 1
    gistogramma_ochkov(fail)                            # 2
    grafik_nabora_ochkov(fail, komanda)                 # 3
    gistogramma_zabroshennyh(fail)                      # 4
    gistogramma_raznicy_v_periode(fail, 2, komanda)     # 5 (второй период)
    gistogramma_procent_overtaimov(fail)                # 6
    print("Готово. Картинки сохранены в папку:", PAPKA_KARTINOK)
