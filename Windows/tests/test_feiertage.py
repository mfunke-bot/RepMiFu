import unittest
from datetime import date

from jahreskalender.feiertage import berechne, buss_und_bettag, ostersonntag


def namen(jahr, land):
    return {f.name: f.datum for f in berechne(jahr, land)}


class FeiertageTest(unittest.TestCase):
    def test_ostern(self):
        self.assertEqual(ostersonntag(2024), date(2024, 3, 31))
        self.assertEqual(ostersonntag(2025), date(2025, 4, 20))
        self.assertEqual(ostersonntag(2027), date(2027, 3, 28))
        self.assertEqual(ostersonntag(2038), date(2038, 4, 25))

    def test_buss_und_bettag(self):
        self.assertEqual(buss_und_bettag(2024), date(2024, 11, 20))
        self.assertEqual(buss_und_bettag(2025), date(2025, 11, 19))

    def test_bayern_2027(self):
        n = namen(2027, "BY")
        self.assertEqual(n["Fronleichnam"], date(2027, 5, 27))
        self.assertEqual(n["Christi Himmelfahrt"], date(2027, 5, 6))
        self.assertIn("Heilige Drei Könige", n)
        self.assertIn("Allerheiligen", n)
        self.assertNotIn("Reformationstag", n)

    def test_stichjahre(self):
        self.assertNotIn("Internationaler Frauentag", namen(2018, "BE"))
        self.assertIn("Internationaler Frauentag", namen(2019, "BE"))
        self.assertNotIn("Internationaler Frauentag", namen(2022, "MV"))
        self.assertIn("Internationaler Frauentag", namen(2023, "MV"))
        self.assertNotIn("Reformationstag", namen(2016, "NI"))
        self.assertIn("Reformationstag (500 Jahre)", namen(2017, "NW"))
        self.assertIn("Reformationstag", namen(2018, "HH"))
        self.assertIn("Tag der Befreiung", namen(2025, "BE"))
        self.assertNotIn("Tag der Befreiung", namen(2026, "BE"))

    def test_anzahl_nrw_2026(self):
        self.assertEqual(len(berechne(2026, "NW")), 11)

    def test_ungueltig(self):
        with self.assertRaises(ValueError):
            berechne(1990, "BY")
        with self.assertRaises(ValueError):
            berechne(2026, "XX")


if __name__ == "__main__":
    unittest.main()
