"""Verify every generated number page's grammar and examples."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pages_wave35 import number_page, age_page, AGES, word, ordinal, short_ord
from public_copy import polish
from public_copy_round4 import number_reviser

class NumberCopyTests(unittest.TestCase):
    def test_all_number_pages(self):
        for n in range(101):
            with self.subTest(n=n):
                data=number_page(n)
                self.assertEqual(data["alias"],f"chisla/{n}")
                examples=next(v for k,v in data["body"] if k=="ul")
                if n:
                    unit="year" if n==1 else "years"
                    self.assertTrue(any(f"I'm {word(n)} {unit} old." in e for e in examples))
                    self.assertTrue(any(f"the {ordinal(n)[0]} page" in e for e in examples))
                    self.assertTrue(any(f"the {ordinal(n)[0]} place" in e for e in examples))
                    self.assertFalse(any(" floor</b>" in e for e in examples))
                else:
                    self.assertEqual(len(examples),2)
    def test_age_articles(self):
        for n in AGES:
            with self.subTest(age=n):
                article = "an" if n in (8, 11, 18) else "a"
                data = str(age_page(n))
                self.assertIn(f"{article} {word(n)}-year-old boy", data)
                self.assertIn(f"{article} {word(n)}-year-old girl", data)
                other = "a" if article == "an" else "an"
                self.assertNotIn(f"{other} {word(n)}-year-old boy", data)
                self.assertNotIn(f"{other} {word(n)}-year-old girl", data)

    def test_ordinal_exceptions(self):
        for n,suffix in [(1,"1st"),(2,"2nd"),(3,"3rd"),(11,"11th"),(12,"12th"),(13,"13th"),(21,"21st"),(22,"22nd"),(23,"23rd"),(100,"100th")]:
            with self.subTest(n=n):
                self.assertEqual(short_ord(n),suffix)
    def test_legacy_fragments_get_same_correction(self):
        for n in range(1,101):
            old=f'<li><b>the {ordinal(n)[0]} floor</b> — {n}-й этаж; <b>the {ordinal(n)[0]} place</b> — {n}-е место</li>'
            revised=polish(old,number_reviser(f"chisla/{n}"))
            self.assertIn(f'<b>the {ordinal(n)[0]} page</b> — {n}-я страница;',revised)
            self.assertEqual(revised,polish(revised,number_reviser(f"chisla/{n}")))
        self.assertIsNone(number_reviser("blog-schot-na-anglijskom"))
        self.assertIsNone(number_reviser("chisla/101"))
        self.assertEqual(polish("<b>I'm one years old.</b>",number_reviser("chisla/1")),"<b>I'm one year old.</b>")

    def test_singular(self):
        rendered=str(number_page(1))
        self.assertIn("I'm one year old.",rendered)
        self.assertNotIn("I'm one years old.",rendered)
        self.assertIn("the first page",rendered)

if __name__=="__main__":
    unittest.main()
