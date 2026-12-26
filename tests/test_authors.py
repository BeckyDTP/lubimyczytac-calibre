# -*- coding: utf-8 -*-
"""
Autorzy: encje HTML w nazwie (zgłoszenie nr 2 – pseudonim w cudzysłowie
trafiał do calibre jako ``&quot;...&quot;``). Sprawdzane jest każde ze źródeł,
z których korzysta ``parse_authors``.

    python3 test_authors.py
"""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_editions import BOOK_PAGE, run_worker, worker
from test_series import PageBrowser
from lxml.html import fromstring

ENCODED = u'Jan &amp;quot;Pseudonim&amp;quot; Testowy'
EXPECTED = u'Jan "Pseudonim" Testowy'


def parse_authors(html):
    """Samo ``parse_authors`` na podanym fragmencie strony."""
    from rare_cases import FakeLog, make_plugin
    w = worker.Worker('https://lubimyczytac.pl/ksiazka/1/x', None, PageBrowser(html), FakeLog(), 0, make_plugin())
    return w.parse_authors(fromstring(html))


class AuthorEntitiesTests(unittest.TestCase):

    def test_meta(self):
        html = u'<html><head><meta property="books:author" content="%s, Anna&amp;nbsp;Druga"></head><body></body></html>' % ENCODED
        self.assertEqual(parse_authors(html), [EXPECTED, u'Anna Druga'])

    def test_data_ga(self):
        html = u'<html><body><section id="container-book" data-ga-book-authors="%s"></section></body></html>' % ENCODED
        self.assertEqual(parse_authors(html), [EXPECTED])

    def test_jsonld(self):
        data = json.dumps({'@type': 'Book', 'author': {'@type': 'Person', 'name': u'Jan &quot;Pseudonim&quot; Testowy'}})
        html = u'<html><head><script type="application/ld+json">%s</script></head><body></body></html>' % data
        self.assertEqual(parse_authors(html), [EXPECTED])

    def test_html_link(self):
        html = u'<html><body><span class="author"><a href="/autor/1/x">%s</a></span></body></html>' % ENCODED
        self.assertEqual(parse_authors(html), [EXPECTED])

    def test_plain_name_unchanged(self):
        html = u'<html><head><meta property="books:author" content="Jan &quot;Pseudonim&quot; Testowy, Zoë O\'Brien"></head><body></body></html>'
        self.assertEqual(parse_authors(html), [EXPECTED, u"Zoë O'Brien"])

    def test_whole_download(self):
        page = BOOK_PAGE.format(id='1', title=u'Tytuł', isbn='9788383612201', editions_markup=u'')
        page = page.replace(u'content="Autor Testowy"', u'content="%s"' % ENCODED)
        results = run_worker(PageBrowser(page), '1')[0]
        self.assertEqual(results[0].authors, [EXPECTED])


if __name__ == '__main__':
    unittest.main()
