# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-radio-provider-camara/main/icon.png' card_color='#880E4F' width='50' height='50' style='vertical-align:bottom'/> Rádio Câmara

The radio of Brazil's Chamber of Deputies for
[ovos-media-provider-radio](https://github.com/emkay-voice/ovos-media-provider-radio): Brazilian music, reports and the
Chamber's sessions, with the programmes of the week, and recordings of them. Made for [Emkay](https://emkay.ai), works on any OpenVoiceOS.

To ask what is on, install [ovos-skill-radio](https://github.com/emkay-voice/ovos-skill-radio) too: the station plays without it.

This is an alpha. It is not made or approved by the Chamber of Deputies.

## Examples

- "O que está passando na Rádio Câmara?"
- "What is on Rádio Câmara?", "when is Samba da Minha Terra on the radio?"
- "Play Rádio Câmara"
- "Play the latest episode of A Voz do Brasil", "play Kalimba from yesterday"

## How to use it

Install it, and turn it on in the control panel under *Library → Radio → Providers*.

The page holds a plain week, so a session that runs over isn't known.

## You turn it on yourself

The Chamber [says](https://www2.camara.leg.br/termo-de-uso-e-politica-de-privacidade) (points 7 and 29) that the information on its site is in the
public domain and free to reproduce when *Câmara dos Deputados* is named as the source. It is shown as the station's sender.

The provider is off until you have read that and turned it on. It

- reads one page with the whole week, at most once a day,
- reads the list of programmes and the programme's own podcast feed when you ask for a recording,
- keeps the programmes on your device, for your own use,
- passes nothing on, and puts nothing on the net again.

The sound comes straight from the station's own address. Whether all this is right for you is yours to judge. This is not legal advice.

## Without the control panel

This provider is turned on in the radio's settings, `~/.config/mycroft/media_providers/radio.json`,
by its name `camara` in `accepted`. It has no other settings.

First read [the Chamber's terms](https://www2.camara.leg.br/termo-de-uso-e-politica-de-privacidade) and [You turn it on
yourself](#you-turn-it-on-yourself) above. Turning it on means you have read and accept them:

```json
{
  "accepted": ["camara"]
}
```

Make the file if it isn't there. If it is, add your line inside its `{ }` and keep the rest. If there already is
an `accepted`, add the name to its list. Restart OpenVoiceOS afterwards. Take the name out of the list to turn it off again.

## In a browser

The programmes can't be read by other web pages. In Emkay in a browser the stations can be played, and the programmes are borrowed from the
radio skill in the house, when you have an Emkay Home.

## Languages

The programmes are in Portuguese. The terms are explained in Emkay's 14 languages; everything except English and Danish is machine translated.

## Tags

#radio #radioguide #brazil #emkay

## Questions and ideas

Ask or share an idea in [Store & Skills](https://github.com/orgs/emkay-voice/discussions/categories/store-skills) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-radio-provider-camara/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen. That is the provider. Source of the programmes: Câmara dos Deputados.
