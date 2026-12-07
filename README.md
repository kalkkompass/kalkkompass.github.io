# Kalkkompass

Statische Website rund um Wasserhärte und die Pflege von Kaffeevollautomat und Spülmaschine. Texte auf Deutsch, Du-Form. Keine Tracker, keine Cookies, noch keine Affiliate-Links.

**Live:** https://kalkkompass.github.io/

**Repository:** https://github.com/kalkkompass/kalkkompass.github.io

## Struktur

```
content/articles/    Ratgeber als Markdown mit YAML-Frontmatter
content/pages/       Impressum, Datenschutz, Hinweise
templates/           HTML-Rahmen
static/              styles.css, rechner.js, favicon.svg
site.json            Basis-URL und Angaben für Impressum/Datenschutz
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

## Impressum und Datenschutz ausfüllen

Leere Felder in `site.json` unter `legal` werden auf der Site als „Angaben folgen in Kürze.“ ausgegeben. Name, Anschrift und E-Mail dort eintragen, dann committen und pushen:

```json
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

## Rechtliches

In Deutschland braucht eine geschäftsmäßige Site (auch mit späteren Affiliate-Links) ein Impressum nach § 5 DDG sowie eine Datenschutzerklärung. Affiliate-Links sind als Werbung zu kennzeichnen; der Text dazu liegt unter `/hinweise/` und im Fuß der Seiten.
