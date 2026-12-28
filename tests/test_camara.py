"""Rádio Câmara's plain week, on real dates."""
import datetime
from zoneinfo import ZoneInfo

import pytest
from ovos_radio_provider_camara import DAYS, CamaraProvider, read_week
from ovos_media_provider_radio.provider import fits

LANGS = ["ca-ES", "da-DK", "de-DE", "en-US", "es-ES", "eu-ES", "fr-FR", "gl-ES", "it-IT", "nb-NO", "nl-NL", "pt-BR", "pt-PT", "sv-SE"]


def at(zone, *when):
    return int(datetime.datetime(*when, tzinfo=ZoneInfo(zone)).timestamp())


def page(days=DAYS):
    def row(clock, title):
        return f'<tr>\n<td><span>{clock}</span></td>\n<td>\n<a href=""><span>{title}</span></a>\n</td></tr>'
    return "".join(f'<div class="tab-pane fade" id="{d}"><table>{row("00:00", "Notícia e Música")}{row("12:00", "Samba &amp; mais " + d)}</table></div>' for d in days)


def test_a_week():
    p = CamaraProvider()
    p.get = lambda address: page()
    start = at("America/Sao_Paulo", 2027, 1, 3)        # a Sunday
    told = p.programmes(start, start + 7 * 86400, ["camara"])["camara"]
    assert len(told) == 16 and (told[0].title, told[0].start, told[0].end) == ("Notícia e Música", start, start + 12 * 3600)
    assert (told[1].title, told[1].end) == ("Samba & mais domingo", start + 86400) and told[3].title == "Samba & mais segunda_feira"


def test_a_page_with_a_day_missing_is_no_answer():
    with pytest.raises(ValueError):
        read_week(page(DAYS[:-1]))


def test_a_recording():
    pages = {"https://www.camara.leg.br/radio/programas": '<a href="https://www.camara.leg.br/radio/164-a-voz-do-brasil" class="x">\n A Voz do Brasil </a>'
             '<a href="https://www.camara.leg.br/radio/394-kalimba"><img></a><a href="https://www.camara.leg.br/radio/394-kalimba">Kalimba</a>',
             "https://www.camara.leg.br/radio/podcasts/164-a-voz-do-brasil":
             '<item><title><![CDATA[Ontem]]></title><pubDate>Mon, 28 Dec 2026 01:00:00 GMT</pubDate><enclosure url="https://x.example/1.mp3" length="0"/></item>'
             '<item><title><![CDATA[Hoje & amanhã]]></title><pubDate>Mon, 28 Dec 2026 15:25:00 GMT</pubDate><enclosure url="https://x.example/2.mp3" length="0"/></item>'}
    p = CamaraProvider()
    p.get = pages.__getitem__
    new, old = p.recordings("a voz do brasil", "pt-BR")
    assert (new.title, new.url, str(new.day), str(old.day)) == ("Hoje & amanhã", "https://x.example/2.mp3", "2026-12-28", "2026-12-27")
    assert p.recordings("genstart", "da-DK") == []


def test_it_is_off_until_its_terms_are_read():
    assert sorted(CamaraProvider.terms) == LANGS and all("camara.leg.br" in t for t in CamaraProvider.terms.values())


def test_its_stations_can_be_used():
    stations = CamaraProvider().stations("da-DK", "DK")
    assert stations and all(not fits(s) and s.url.startswith("https://") and s.site.startswith("https://") for s in stations)
    assert any(s.main for s in stations) and CamaraProvider.browser is False
