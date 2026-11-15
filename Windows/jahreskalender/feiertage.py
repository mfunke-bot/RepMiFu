"""Gesetzliche Feiertage in Deutschland je Bundesland."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

# Unterstützter Zeitraum. Vor 1995 galten andere Regeln (z. B. Buß- und Bettag bundesweit).
JAHR_MIN = 1995
JAHR_MAX = 2100

BUNDESLAENDER: dict[str, str] = {
    "BW": "Baden-Württemberg",
    "BY": "Bayern",
    "BE": "Berlin",
    "BB": "Brandenburg",
    "HB": "Bremen",
    "HH": "Hamburg",
    "HE": "Hessen",
    "MV": "Mecklenburg-Vorpommern",
    "NI": "Niedersachsen",
    "NW": "Nordrhein-Westfalen",
    "RP": "Rheinland-Pfalz",
    "SL": "Saarland",
    "SN": "Sachsen",
    "ST": "Sachsen-Anhalt",
    "SH": "Schleswig-Holstein",
    "TH": "Thüringen",
}

MONATSNAMEN = ["Januar", "Februar", "März", "April", "Mai", "Juni",
               "Juli", "August", "September", "Oktober", "November", "Dezember"]
WOCHENTAGE_KURZ = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]


@dataclass(frozen=True)
class Feiertag:
    datum: date
    name: str
    regional: bool = False      # True = gilt nur in Teilen des Bundeslandes
    hinweis: str | None = None


def ostersonntag(jahr: int) -> date:
    """Gaußsche Osterformel (anonymer gregorianischer Algorithmus)."""
    a = jahr % 19
    b, c = divmod(jahr, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    monat, tag = divmod(h + l - 7 * m + 114, 31)
    return date(jahr, monat, tag + 1)


def buss_und_bettag(jahr: int) -> date:
    """Mittwoch vor dem 23. November."""
    t22 = date(jahr, 11, 22)
    return t22 - timedelta(days=(t22.weekday() - 2) % 7)


def berechne(jahr: int, land: str) -> list[Feiertag]:
    if land not in BUNDESLAENDER:
        raise ValueError(f"Unbekanntes Bundesland: {land}")
    if not JAHR_MIN <= jahr <= JAHR_MAX:
        raise ValueError(f"Jahr muss zwischen {JAHR_MIN} und {JAHR_MAX} liegen")

    ostern = ostersonntag(jahr)
    liste: list[Feiertag] = []

    def add(m: int, d: int, name: str, regional: bool = False, hinweis: str | None = None) -> None:
        liste.append(Feiertag(date(jahr, m, d), name, regional, hinweis))

    def add_ostern(offset: int, name: str, regional: bool = False, hinweis: str | None = None) -> None:
        liste.append(Feiertag(ostern + timedelta(days=offset), name, regional, hinweis))

    # Bundesweit
    add(1, 1, "Neujahr")
    add_ostern(-2, "Karfreitag")
    add_ostern(1, "Ostermontag")
    add(5, 1, "Tag der Arbeit")
    add_ostern(39, "Christi Himmelfahrt")
    add_ostern(50, "Pfingstmontag")
    add(10, 3, "Tag der Deutschen Einheit")
    add(12, 25, "1. Weihnachtstag")
    add(12, 26, "2. Weihnachtstag")

    if land in ("BW", "BY", "ST"):
        add(1, 6, "Heilige Drei Könige")

    if (land == "BE" and jahr >= 2019) or (land == "MV" and jahr >= 2023):
        add(3, 8, "Internationaler Frauentag")

    if land in ("BB", "HE"):
        add_ostern(0, "Ostersonntag")
        add_ostern(49, "Pfingstsonntag")

    if land == "BE" and jahr in (2020, 2025):
        add(5, 8, "Tag der Befreiung")

    if land in ("BW", "BY", "HE", "NW", "RP", "SL"):
        add_ostern(60, "Fronleichnam")
    elif land == "SN":
        add_ostern(60, "Fronleichnam", True, "nur in einigen Gemeinden im Landkreis Bautzen")
    elif land == "TH":
        add_ostern(60, "Fronleichnam", True,
                   "nur in Gemeinden mit überwiegend katholischer Bevölkerung (Eichsfeld u. a.)")

    if land == "BY":
        add(8, 8, "Augsburger Friedensfest", True, "nur im Stadtgebiet Augsburg")

    if land == "SL":
        add(8, 15, "Mariä Himmelfahrt")
    elif land == "BY":
        add(8, 15, "Mariä Himmelfahrt", True, "nur in Gemeinden mit überwiegend katholischer Bevölkerung")

    if land == "TH" and jahr >= 2019:
        add(9, 20, "Weltkindertag")

    if (land in ("BB", "MV", "SN", "ST", "TH")
            or (land in ("HB", "HH", "NI", "SH") and jahr >= 2018)
            or jahr == 2017):
        add(10, 31, "Reformationstag (500 Jahre)" if jahr == 2017 else "Reformationstag")

    if land in ("BW", "BY", "NW", "RP", "SL"):
        add(11, 1, "Allerheiligen")

    if land == "SN":
        liste.append(Feiertag(buss_und_bettag(jahr), "Buß- und Bettag"))

    return sorted(liste, key=lambda f: f.datum)
