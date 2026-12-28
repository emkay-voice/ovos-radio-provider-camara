# Copyright 2026 emkay-voice
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Rádio Câmara for ovos-media-provider-radio: the radio of Brazil's Chamber of Deputies, with its programmes for the week,
and recordings of them.

The Chamber says that what is on its site is in the public domain and free to use when "Câmara dos Deputados" is named as the
source, which the station's sender does here. Off until the user has read that (`terms`).
"""
import datetime
import html
import json
import re
import time
from email.utils import parsedate_to_datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from ovos_broadcast_guide import sure
from ovos_media_provider_radio.provider import Programme, RadioProvider, Station, fetch

GUIDE = "https://www.camara.leg.br/radio/programacao"
#: every programme, and the feed each has
PROGRAMMES = "https://www.camara.leg.br/radio/programas"
FEED = "https://www.camara.leg.br/radio/podcasts/{page}"
STREAM = "https://stream3.camara.leg.br/radiocamara1t64"        # as on camara.leg.br/radio
ZONE = ZoneInfo("America/Sao_Paulo")
#: says who is asking
AGENT = {"User-Agent": "ovos-radio-provider-camara (+https://github.com/emkay-voice/ovos-radio-provider-camara)"}
#: the page's names for the days, Monday first
DAYS = ["segunda_feira", "ter_a_feira", "quarta_feira", "quinta_feira", "sexta_feira", "s_bado", "domingo"]


def read_week(page):
    """[[(hour, minute, title)] for Monday to Sunday] of the page, which holds a plain week."""
    parts = re.split(r'class="tab-pane[^"]*"\s+id="([^"]+)"', page)
    told = dict(zip(parts[1::2], parts[2::2]))
    out = []
    for day in DAYS:
        rows = re.findall(r"<td><span>\s*(\d\d):(\d\d)\s*</span></td>\s*<td>(.*?)</td>", told.get(day, ""), re.S)
        rows = [(int(h), int(m), " ".join(html.unescape(re.sub(r"<[^>]+>", " ", t)).split())) for h, m, t in rows]
        out.append(sorted(r for r in rows if r[2] and r[0] < 24))
    if not all(out):
        raise ValueError("Rádio Câmara's page looks different than it did")
    return out


def week(plan, start, end):
    """The plan as [Programme] from `start` to `end`; a programme lasts until the next one."""
    day, last = (datetime.datetime.fromtimestamp(t, ZONE).date() for t in (start - 86400, end + 86400))
    rows = []
    while day <= last:
        rows += [(int(datetime.datetime.combine(day, datetime.time(h, m), ZONE).timestamp()), t) for h, m, t in plan[day.weekday()]]
        day += datetime.timedelta(days=1)
    return [Programme(at, title, to) for (at, title), (to, _) in zip(rows, rows[1:]) if to > start and at < end]


def read_names(page):
    """{the name of a programme's page: its title}."""
    found = re.findall(r'<a href="https://www\.camara\.leg\.br/radio/(\d+-[a-z0-9-]+)"[^>]*>(.*?)</a>', page, re.S)
    return {link: title for link, title in ((link, " ".join(html.unescape(re.sub(r"<[^>]+>", " ", t)).split())) for link, t in found) if title}


def read_feed(text):
    """The recordings in a programme's feed, the newest first."""
    found = []
    for item in re.findall(r"<item>(.*?)</item>", text, re.S):
        url, title = re.search(r'<enclosure[^>]*url="(https://[^"]+)"', item), re.search(r"<title>(.*?)</title>", item, re.S)
        sent = re.search(r"<pubDate>(.*?)</pubDate>", item)
        if url and title and sent:
            sent = parsedate_to_datetime(sent[1]).astimezone(ZONE)
            title = html.unescape(re.sub(r"<!\[CDATA\[(.*?)\]\]>", r"\1", title[1], flags=re.S)).strip()
            found.append(Programme(int(sent.timestamp()), title, url=html.unescape(url[1]), day=sent.date()))
    return sorted(found, key=lambda p: -p.start)


class CamaraProvider(RadioProvider):
    name, title = "camara", "Rádio Câmara"
    why = "What is on the Chamber's site is in the public domain, when Câmara dos Deputados is named as the source."
    terms = json.loads((Path(__file__).parent / "terms.json").read_text(encoding="utf-8"))
    days, steady = 7, True        # one page holds the week, and it seldom changes
    browser = False
    get = staticmethod(lambda address: fetch(address, **AGENT).decode("utf-8", "replace"))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.named = (0, {})                     # when the list of programmes was read, and what it said

    def recordings(self, words, lang, day=None):
        if time.time() - self.named[0] > 86400:
            self.named = (time.time(), read_names(self.get(PROGRAMMES)))
        alike, page = max(((sure(words, title), page) for page, title in self.named[1].items()), default=(0, ""))
        return read_feed(self.get(FEED.format(page=page))) if alike >= 0.7 else []

    def stations(self, lang, country):
        return [Station("camara", "Rádio Câmara", "Câmara dos Deputados", STREAM, ["radio camara", "rádio câmara brasília"],
                        "https://www.camara.leg.br/radio")]

    def programmes(self, start, end, stations):
        return {"camara": week(read_week(self.get(GUIDE)), start, end + 86400)}        # a day more: what is on once a week is always there
