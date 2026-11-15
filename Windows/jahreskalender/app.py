"""Windows-Oberfläche (tkinter)."""
from __future__ import annotations

import os
import sys
import tkinter as tk
from datetime import date
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from . import pdf
from .feiertage import BUNDESLAENDER, JAHR_MAX, JAHR_MIN, WOCHENTAGE_KURZ, berechne


def _ressource(name: str) -> Path:
    """Pfad zu mitgelieferten Dateien – auch in der mit PyInstaller gebauten .exe."""
    basis = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
    return basis / name


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Jahreskalender")
        self.minsize(520, 480)
        try:
            self.iconbitmap(default=str(_ressource("icon.ico")))
        except tk.TclError:
            pass

        self.jahr_var = tk.StringVar(value=str(date.today().year + 1))
        namen = list(BUNDESLAENDER.values())
        self.land_var = tk.StringVar(value=BUNDESLAENDER["BY"])
        self.oeffnen_var = tk.BooleanVar(value=True)

        rahmen = ttk.Frame(self, padding=16)
        rahmen.pack(fill="both", expand=True)
        rahmen.columnconfigure(1, weight=1)
        rahmen.rowconfigure(4, weight=1)

        ttk.Label(rahmen, text="Jahr:").grid(row=0, column=0, sticky="w", pady=4)
        jahr = ttk.Spinbox(rahmen, from_=JAHR_MIN, to=JAHR_MAX, textvariable=self.jahr_var, width=8)
        jahr.grid(row=0, column=1, sticky="w", pady=4)

        ttk.Label(rahmen, text="Bundesland:").grid(row=1, column=0, sticky="w", pady=4)
        land = ttk.Combobox(rahmen, values=namen, textvariable=self.land_var, state="readonly", width=28)
        land.grid(row=1, column=1, sticky="w", pady=4)

        knoepfe = ttk.Frame(rahmen)
        knoepfe.grid(row=2, column=0, columnspan=2, sticky="w", pady=(10, 6))
        ttk.Button(knoepfe, text="PDF erstellen …", command=self.erstelle_pdf).pack(side="left")
        ttk.Checkbutton(knoepfe, text="PDF danach öffnen", variable=self.oeffnen_var).pack(side="left", padx=12)

        self.ueberschrift = ttk.Label(rahmen, font=("Segoe UI", 10, "bold"))
        self.ueberschrift.grid(row=3, column=0, columnspan=2, sticky="w", pady=(8, 2))

        self.liste = ttk.Treeview(rahmen, columns=("datum", "name", "hinweis"), show="headings", height=14)
        self.liste.heading("datum", text="Datum")
        self.liste.heading("name", text="Feiertag")
        self.liste.heading("hinweis", text="Hinweis")
        self.liste.column("datum", width=90, stretch=False)
        self.liste.column("name", width=180)
        self.liste.column("hinweis", width=220)
        self.liste.tag_configure("regional", foreground="#d9730d")
        self.liste.grid(row=4, column=0, columnspan=2, sticky="nsew")
        leiste = ttk.Scrollbar(rahmen, orient="vertical", command=self.liste.yview)
        leiste.grid(row=4, column=2, sticky="ns")
        self.liste.configure(yscrollcommand=leiste.set)

        self.jahr_var.trace_add("write", lambda *_: self.aktualisiere())
        self.land_var.trace_add("write", lambda *_: self.aktualisiere())
        self.aktualisiere()

    def _eingabe(self) -> tuple[int, str] | None:
        try:
            jahr = int(self.jahr_var.get().strip())
        except ValueError:
            return None
        if not JAHR_MIN <= jahr <= JAHR_MAX:
            return None
        kuerzel = next(k for k, v in BUNDESLAENDER.items() if v == self.land_var.get())
        return jahr, kuerzel

    def aktualisiere(self) -> None:
        self.liste.delete(*self.liste.get_children())
        eingabe = self._eingabe()
        if eingabe is None:
            self.ueberschrift.configure(text=f"Bitte ein Jahr zwischen {JAHR_MIN} und {JAHR_MAX} eingeben.",
                                        foreground="red")
            return
        jahr, land = eingabe
        self.ueberschrift.configure(text=f"Feiertage {jahr} – {BUNDESLAENDER[land]}", foreground="")
        for f in berechne(jahr, land):
            d = f.datum
            self.liste.insert("", "end", tags=("regional",) if f.regional else (),
                              values=(f"{WOCHENTAGE_KURZ[d.weekday()]} {d.day:02d}.{d.month:02d}.",
                                      f.name, f.hinweis or ""))

    def erstelle_pdf(self) -> None:
        eingabe = self._eingabe()
        if eingabe is None:
            messagebox.showerror("Jahreskalender", f"Bitte ein Jahr zwischen {JAHR_MIN} und {JAHR_MAX} eingeben.")
            return
        jahr, land = eingabe
        ziel = filedialog.asksaveasfilename(
            title="Kalender speichern",
            defaultextension=".pdf",
            filetypes=[("PDF-Dateien", "*.pdf")],
            initialfile=f"Jahreskalender_{jahr}_{land}.pdf",
        )
        if not ziel:
            return
        try:
            pdf.erzeuge(jahr, land, ziel)
        except OSError as fehler:
            messagebox.showerror("Jahreskalender", f"PDF konnte nicht gespeichert werden:\n{fehler}")
            return
        if self.oeffnen_var.get() and hasattr(os, "startfile"):
            os.startfile(ziel)  # nur unter Windows vorhanden
        else:
            messagebox.showinfo("Jahreskalender", f"PDF gespeichert:\n{ziel}")


def main() -> None:
    App().mainloop()
