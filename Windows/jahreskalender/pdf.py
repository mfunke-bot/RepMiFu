"""Erzeugt einen Jahreskalender als einseitiges PDF (A4 quer)."""
from __future__ import annotations

import calendar
import math
from datetime import date

from reportlab.lib.colors import Color, black, white
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas

from .feiertage import BUNDESLAENDER, MONATSNAMEN, WOCHENTAGE_KURZ, Feiertag, berechne

BREITE, HOEHE = landscape(A4)
RAND = 24

ROT = Color(0.80, 0.10, 0.10)
ORANGE = Color(0.95, 0.55, 0.10)
WOCHENENDE = Color(0.92, 0.92, 0.92)
GRAU_KW = Color(0.55, 0.55, 0.55)
LINIE = Color(0.70, 0.70, 0.70)
DUNKELGRAU = Color(0.33, 0.33, 0.33)

NORMAL, FETT, KURSIV = "Helvetica", "Helvetica-Bold", "Helvetica-Oblique"


class _Seite:
    """Hilfsklasse: Koordinaten von oben links (wie in der iOS-Version)."""

    def __init__(self, c: Canvas) -> None:
        self.c = c

    def text(self, s: str, x: float, y: float, w: float, h: float, font: str, groesse: float,
             farbe: Color, ausrichtung: str = "mitte") -> None:
        # bei Überlänge kürzen
        while stringWidth(s, font, groesse) > w and len(s) > 1:
            s = s[:-2] + "…"
        tw = stringWidth(s, font, groesse)
        if ausrichtung == "links":
            tx = x
        elif ausrichtung == "rechts":
            tx = x + w - tw
        else:
            tx = x + (w - tw) / 2
        baseline = HOEHE - (y + h / 2) - groesse * 0.35
        self.c.setFillColor(farbe)
        self.c.setFont(font, groesse)
        self.c.drawString(tx, baseline, s)

    def rechteck(self, x: float, y: float, w: float, h: float, *, fuellung: Color | None = None,
                 rahmen: Color | None = None, linie: float = 0.5, radius: float = 0) -> None:
        self.c.setLineWidth(linie)
        if fuellung is not None:
            self.c.setFillColor(fuellung)
        if rahmen is not None:
            self.c.setStrokeColor(rahmen)
        self.c.roundRect(x, HOEHE - y - h, w, h, radius,
                         stroke=1 if rahmen is not None else 0, fill=1 if fuellung is not None else 0)

    def linie(self, x1: float, y1: float, x2: float, y2: float, farbe: Color = LINIE, staerke: float = 0.5) -> None:
        self.c.setStrokeColor(farbe)
        self.c.setLineWidth(staerke)
        self.c.line(x1, HOEHE - y1, x2, HOEHE - y2)


def _datum_text(d: date) -> str:
    return f"{WOCHENTAGE_KURZ[d.weekday()]} {d.day:02d}.{d.month:02d}."


def erzeuge(jahr: int, land: str, ziel: str) -> None:
    """Schreibt den Kalender für `jahr` und Bundesland-Kürzel `land` nach `ziel`."""
    feiertage = berechne(jahr, land)
    nach_tag: dict[date, Feiertag] = {}
    for f in feiertage:  # landesweite Feiertage haben Vorrang vor regionalen
        if f.datum not in nach_tag or nach_tag[f.datum].regional:
            nach_tag[f.datum] = f

    c = Canvas(ziel, pagesize=(BREITE, HOEHE))
    c.setTitle(f"Jahreskalender {jahr} – {BUNDESLAENDER[land]}")
    c.setCreator("Jahreskalender")
    s = _Seite(c)

    ix, iy, iw, ih = RAND, RAND, BREITE - 2 * RAND, HOEHE - 2 * RAND

    # Titel
    titel_h = 30
    s.text(f"Jahreskalender {jahr}", ix, iy, iw, titel_h, FETT, 22, black, "links")
    s.text(BUNDESLAENDER[land], ix, iy, iw, titel_h, FETT, 16, DUNKELGRAU, "rechts")

    # Legende unten
    spalten, zeilen_h = 4, 10
    zeilen = math.ceil(len(feiertage) / spalten)
    hinweise = [f for f in feiertage if f.regional]
    legende_h = 14 + zeilen * zeilen_h + len(hinweise) * 9 + 4
    legende_y = iy + ih - legende_h
    _legende(s, feiertage, hinweise, ix, legende_y, iw, spalten, zeilen_h)

    # Monatsraster 4 × 3
    raster_y = iy + titel_h + 8
    raster_h = legende_y - raster_y - 8
    m_sp, m_ze, abstand = 4, 3, 14
    m_b = (iw - abstand * (m_sp - 1)) / m_sp
    m_h = (raster_h - abstand * (m_ze - 1)) / m_ze
    for monat in range(1, 13):
        sp, ze = (monat - 1) % m_sp, (monat - 1) // m_sp
        _monat(s, jahr, monat, ix + sp * (m_b + abstand), raster_y + ze * (m_h + abstand), m_b, m_h, nach_tag)

    c.showPage()
    c.save()


def _monat(s: _Seite, jahr: int, monat: int, x: float, y: float, w: float, h: float,
           feiertage: dict[date, Feiertag]) -> None:
    kopf_h = 16
    s.text(MONATSNAMEN[monat - 1], x, y, w, kopf_h, FETT, 11, black, "links")

    zell_b = w / 8  # KW + Mo…So
    wt_h = 11
    wt_y = y + kopf_h
    s.text("KW", x, wt_y, zell_b, wt_h, NORMAL, 6.5, GRAU_KW)
    for i, wt in enumerate(WOCHENTAGE_KURZ):
        s.text(wt, x + (i + 1) * zell_b, wt_y, zell_b, wt_h, FETT, 7, ROT if i == 6 else DUNKELGRAU)
    s.linie(x, wt_y + wt_h, x + w, wt_y + wt_h)

    raster_y = wt_y + wt_h + 1
    zell_h = (y + h - raster_y) / 6
    erster = date(jahr, monat, 1).weekday()  # 0 = Montag
    letzte_zeile = -1

    for d in range(1, calendar.monthrange(jahr, monat)[1] + 1):
        tag = date(jahr, monat, d)
        pos = erster + d - 1
        zeile, spalte = divmod(pos, 7)
        zx = x + (spalte + 1) * zell_b
        zy = raster_y + zeile * zell_h

        if zeile != letzte_zeile:
            letzte_zeile = zeile
            s.text(str(tag.isocalendar()[1]), x, zy, zell_b, zell_h, NORMAL, 6.5, GRAU_KW)

        farbe, font = black, NORMAL
        if spalte >= 5:
            s.rechteck(zx + 1, zy + 1, zell_b - 2, zell_h - 2, fuellung=WOCHENENDE)
            if spalte == 6:
                farbe = ROT

        f = feiertage.get(tag)
        if f is not None:
            font = FETT
            if f.regional:
                s.rechteck(zx + 1, zy + 1, zell_b - 2, zell_h - 2, rahmen=ORANGE, linie=1.2, radius=2.5)
                farbe = ORANGE
            else:
                s.rechteck(zx + 1, zy + 1, zell_b - 2, zell_h - 2, fuellung=ROT, radius=2.5)
                farbe = white

        s.text(str(d), zx, zy, zell_b, zell_h, font, 8, farbe)


def _legende(s: _Seite, feiertage: list[Feiertag], hinweise: list[Feiertag], x: float, y: float,
             w: float, spalten: int, zeilen_h: float) -> None:
    s.linie(x, y, x + w, y)

    y0 = y + 3
    s.text("Feiertage:", x, y0, 60, 10, FETT, 8, black, "links")
    sx = x + w - 260
    s.rechteck(sx, y0 + 1, 12, 8, fuellung=ROT, radius=2)
    s.text("gesetzlicher Feiertag", sx + 16, y0, 100, 10, NORMAL, 7, black, "links")
    sx += 120
    s.rechteck(sx, y0 + 1, 12, 8, rahmen=ORANGE, linie=1.2, radius=2)
    s.text("nur regional (*)", sx + 16, y0, 120, 10, NORMAL, 7, black, "links")

    zeilen = max(math.ceil(len(feiertage) / spalten), 1)
    spalten_b = w / spalten
    liste_y = y + 14
    for i, f in enumerate(feiertage):
        sp, ze = divmod(i, zeilen)
        zx, zy = x + sp * spalten_b, liste_y + ze * zeilen_h
        s.text(_datum_text(f.datum), zx, zy, 52, zeilen_h, NORMAL, 7.5, ORANGE if f.regional else ROT, "links")
        s.text(f.name + (" *" if f.regional else ""), zx + 54, zy, spalten_b - 56, zeilen_h,
               NORMAL, 7.5, black, "links")

    hy = liste_y + zeilen * zeilen_h + 2
    for f in hinweise:
        s.text(f"* {f.name}: {f.hinweis or 'nur regional'}", x, hy, w, 9, KURSIV, 6.5, DUNKELGRAU, "links")
        hy += 9
