# Kalkkompass

Statische Website rund um Wasserhärte und die Pflege von Kaffeevollautomat und Spülmaschine. Texte auf Deutsch, Du-Form. Keine Tracker, keine Cookies, noch keine Affiliate-Links.

**Arbeitsname:** Kalkkompass (vorgeschlagen für kalkkompass.de)

**Alternativen:** Kalklotse (kalklotse.de), Härtekompass (haertekompass.de)

Die Domainprüfung vom 7. Dezember 2026 (Europe/Berlin) steht im Projektbericht; vor einem Kauf bei [DENIC WebWhois](https://webwhois.denic.de/) gegenprüfen.

## Struktur

```
content/articles/    Ratgeber als Markdown mit YAML-Frontmatter
content/pages/       Impressum, Datenschutz, Hinweise
templates/           HTML-Rahmen (base, home, article, page, rechner, calculator)
static/              styles.css, rechner.js, favicon.svg
build.py             Generator, ohne Python-Abhängigkeiten
public-site/         erzeugte Website (nicht von Hand pflegen; Name bewusst nicht dist/build/out)
```

Frontmatter eines Artikels:

```yaml
---
title: "Titel"
slug: url-slug
description: "Eine satzlange Beschreibung."
date: 2026-12-07
updated: 2026-12-07
---
```

Im Fließtext erlaubt: Überschriften, Listen, Links, Tabellen, Zitate und der Platzhalter `{{affiliate:slot}}`. Bekannte Slots: `entkalker`, `wasserfilter`, `haertestreifen`, `regeneriersalz`, `klarspueler`, `reiniger-tabs`, `reinigungstabletten`. Der Platzhalter wird zu einem sichtbaren, noch nicht verlinkten Produkthinweis.

## Artikel anlegen

1. Datei in `content/articles/` anlegen, Frontmatter und Text schreiben.
2. Quellen an das Ende setzen und verlinken.
3. `python3 build.py` ausführen.
4. Ergebnis unter `public-site/<slug>/index.html` prüfen.

## Bauen und lokal ansehen

```bash
cd kaffee-pflege-site
python3 build.py
python3 -m http.server 4173 --directory public-site
```

Dann http://127.0.0.1:4173/ öffnen. Den Rechner bitte einmal mit einem Beispielwert (etwa 18 °dH) abschicken.

## Veröffentlichen

Die Site ist rein statisch. Zielordner ist immer `public-site/`.

### GitHub Pages

1. Dieses Repository zu GitHub übertragen.
2. In den Repository-Einstellungen GitHub Pages aktivieren.
3. Entweder den Inhalt von `public-site/` in den Zweig `gh-pages` legen oder eine Action einrichten, die nach jedem `python3 build.py` genau diesen Ordner veröffentlicht.
4. Wenn die Site in einem Unterpfad liegt (`https://<konto>.github.io/<repo>/`), in `build.py` bei Bedarf `SITE["base_url"]` und die Pfade in den Templates anpassen (derzeit sind die Links root-relativ: `/styles.css`, `/rechner/`).

### Cloudflare Pages

1. Das Repository bei Cloudflare Pages anbinden.
2. Build-Befehl: `python3 build.py`
3. Ausgabeverzeichnis: `public-site`
4. Python-Version im Dashboard auf 3.x setzen, falls der Build den Interpreter sucht.

Danach optionale eigene Domain auf die Pages-Projektseite zeigen lassen. Vor dem öffentlichen Start die Platzhalter `[NAME]`, `[ADRESSE]`, `[E-MAIL]` in Impressum und Datenschutz ersetzen und den Hosting-Absatz in der Datenschutzerklärung ausfüllen.

## Rechtliches vor dem Livegang

In Deutschland braucht eine geschäftsmäßige Site (auch mit späteren Affiliate-Links) ein Impressum nach § 5 DDG sowie eine Datenschutzerklärung. Affiliate-Links sind als Werbung zu kennzeichnen; der Text dazu liegt unter `/hinweise/` und im Fuß der Seiten.
