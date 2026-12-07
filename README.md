# Kalkkompass

Statische Website rund um Wasserhärte und die Pflege von Kaffeevollautomat und Spülmaschine. Texte auf Deutsch, Du-Form. Keine Tracker, keine Cookies. Derzeit eine private Informationsseite ohne Werbung und ohne Affiliate-Links.

**Live:** https://kalkkompass.github.io/

**Repository:** https://github.com/kalkkompass/kalkkompass.github.io

## Struktur

```
content/articles/    Ratgeber als Markdown mit YAML-Frontmatter
content/pages/       Impressum, Datenschutz, Hinweise
templates/           HTML-Rahmen
static/              styles.css, rechner.js, favicon.svg
site.json            Basis-URL, Schalter `show_impressum`, GoatCounter-Code und Angaben für Impressum/Datenschutz
build.py             Generator, ohne Python-Abhängigkeiten
public-site/         wird lokal und in GitHub Actions erzeugt, nicht ins Repo gelegt
.github/workflows/pages.yml   Build und Deploy nach GitHub Pages
```

Frontmatter eines Artikels:

```yaml
---
title: "Titel"
slug: url-slug
description: "Eine satzlange Beschreibung."
date: 2026-12-07
updated: 2026-12-07
order: 6
---
```

Im Fließtext erlaubt: Überschriften, Listen, Links, Tabellen, Zitate und der Platzhalter `{{affiliate:slot}}`. Bekannte Slots: `entkalker`, `wasserfilter`, `haertestreifen`, `regeneriersalz`, `klarspueler`, `reiniger-tabs`, `reinigungstabletten`. Der Platzhalter wird zu einem sichtbaren, noch nicht verlinkten Produkthinweis.

## Artikel anlegen (nachtweiser Ablauf)

1. Datei in `content/articles/` anlegen, Frontmatter und Text schreiben.
2. Quellen an das Ende setzen und verlinken.
3. Optional lokal prüfen: `python3 build.py`, dann `python3 -m http.server 4173 --directory public-site`.
4. Committen und nach `main` pushen. Die GitHub-Action baut die Site und veröffentlicht sie automatisch unter https://kalkkompass.github.io/.

## Impressum und Datenschutz

Die Impressum-Seite wird über `show_impressum` in `site.json` gesteuert. Steht der Schalter auf `false`, wird die Seite nicht gebaut und erscheint weder in Navigation, Fußzeile noch Sitemap. Die Datei `content/pages/impressum.md` und die Felder unter `legal` bleiben erhalten, damit sich das Impressum später wieder einschalten lässt.

**Wichtig:** Bevor der erste Affiliate-Link oder die erste Werbung auf die Site kommt, muss `show_impressum` wieder auf `true` stehen und die Felder unter `legal` vollständig ausgefüllt sein (Name, ladungsfähige Anschrift, E-Mail). Erst dann committen und pushen.

Leere Felder in `site.json` unter `legal` werden auf der Impressum-Seite als „Angaben folgen in Kürze.“ ausgegeben:

```json
"show_impressum": false,
"legal": {
  "name": "",
  "address": "",
  "email": "",
  "phone": "",
  "ust_id": "",
  "hosting_provider": "…",
  "hosting_privacy_url": "…"
}
```

In `site.json` schaltet `"goatcounter": "kalkkompass"` den cookielosen Besucherzähler ein (Skript in jeder Seite). Ein leerer Wert entfernt ihn wieder. `"google_site_verification"` setzt den Bestätigungs-Meta-Tag für die Google Search Console; ohne Wert entfällt der Tag.

## Rechtliches

In Deutschland braucht eine geschäftsmäßige Site (auch mit Affiliate-Links) ein Impressum nach § 5 DDG sowie eine Datenschutzerklärung. Affiliate-Links sind als Werbung zu kennzeichnen; der vorbereitete Text dazu liegt unter `/hinweise/` und im Fuß der Seiten. Die Site bleibt privat und ohne Werbung, solange das Impressum ausgeblendet ist.
