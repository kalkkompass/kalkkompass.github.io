(function () {
  "use strict";

  // 1 mmol/l CaCO3 = 5,6 °dH = 10 °fH = 100 mg/l bzw. ppm (als CaCO3).
  // Die °dH-Grenzen 8,4 und 14 folgen daraus aus § 9 WRMG (1,5 und 2,5 mmol/l).
  var MMOL_PER_DH = 1 / 5.6;
  var FH_PER_MMOL = 10;
  var PPM_PER_MMOL = 100;

  var RANGE = {
    weich: { label: "weich", cls: "is-weich", summary: "weniger als 1,5 mmol/l Calciumcarbonat (weniger als 8,4 °dH)" },
    mittel: { label: "mittel", cls: "is-mittel", summary: "1,5 bis 2,5 mmol/l Calciumcarbonat (8,4 bis 14 °dH)" },
    hart: { label: "hart", cls: "is-hart", summary: "mehr als 2,5 mmol/l Calciumcarbonat (mehr als 14 °dH)" }
  };

  // Typische Mittenwerte nur für die Streifen-Auswahl (keine Messung).
  var STRIP_DH = { weich: 6, mittel: 11, hart: 18 };

  function toMmol(value, unit) {
    if (unit === "mmol") return value;
    if (unit === "dh") return value * MMOL_PER_DH;
    if (unit === "fh") return value / FH_PER_MMOL;
    if (unit === "ppm") return value / PPM_PER_MMOL;
    return value * MMOL_PER_DH;
  }

  function fromMmol(mmol) {
    return {
      mmol: mmol,
      dh: mmol * 5.6,
      fh: mmol * FH_PER_MMOL,
      ppm: mmol * PPM_PER_MMOL
    };
  }

  function rangeFromMmol(mmol) {
    if (mmol < 1.5) return "weich";
    if (mmol <= 2.5) return "mittel";
    return "hart";
  }

  function fmt(n, digits) {
    return n.toLocaleString("de-DE", { minimumFractionDigits: digits, maximumFractionDigits: digits });
  }

  function settingGuidance(key, dh) {
    var lines = [];
    lines.push("Viele Vollautomaten sind ab Werk auf die höchste Härtestufe gestellt. Stellst du den gemessenen Wert ein, kommt die Entkalkungsaufforderung näher an den tatsächlichen Kalkanfall. Liegt dein Wert zwischen zwei Gerätestufen, ist die höhere (härtere) Stufe die vorsichtigere Wahl, weil das Gerät früher erinnert.");
    if (dh >= 1 && dh <= 30) {
      var siemens;
      if (dh <= 7) siemens = "Stufe 1 (1–7 °dH)";
      else if (dh <= 14) siemens = "Stufe 2 (8–14 °dH)";
      else if (dh <= 21) siemens = "Stufe 3 (15–21 °dH)";
      else siemens = "Stufe 4 (22–30 °dH)";
      lines.push("Bei Siemens-EQ.6-Geräten der Baureihe TE6 nennt die Gebrauchsanleitung diese vier Stufen: " + siemens + ". Andere Marken nutzen eigene Skalen (oft 1–4 oder direkt °dH). Immer die eigene Anleitung prüfen.");
    }
    if (key === "weich") {
      lines.push("Bei weichem Wasser kann die werkseitige Höchststufe unnötig oft zum Entkalken auffordern. Trotzdem: nicht niedriger einstellen, als du gemessen hast.");
    }
    return lines;
  }

  function intervalGuidance(key) {
    if (key === "hart") {
      return "Einen festen Kalender („alle acht Wochen“) geben die Hersteller in den hier ausgewerteten Anleitungen nicht vor. Die Aufforderung hängt von der eingestellten Härte und deinem Wasserverbrauch ab. Bei hartem Wasser kommt sie typischerweise früher – plane die Entkalkung ein, sobald das Gerät sie anzeigt, und schiebe sie nicht auf.";
    }
    if (key === "mittel") {
      return "Einen festen Kalender nennen die ausgewerteten Anleitungen nicht. Entscheidend sind die Geräteeinstellung und wie viel Wasser du durchsetzt. Folgst du der Anzeige deines Automaten, liegst du näher an der Herstellerlogik als an einem selbst gewählten Wochenrhythmus.";
    }
    return "Bei weichem Wasser und korrekt eingestellter Stufe kann es länger dauern, bis die Entkalkungsanzeige erscheint. Das ist kein Freibrief, die Anzeige zu ignorieren, sobald sie kommt.";
  }

  function filterGuidance(key, dh) {
    if (dh >= 10) {
      return "Ab etwa 10 °dH empfehlen einzelne Hersteller ausdrücklich eine Filterpatrone im Wassertank (so etwa Jura für CLARIS in der Anleitung der A9/A900). Ein Filter kann den Kalkanfall senken, ersetzt das Entkalken aber nicht bei jedem Gerät. De’Longhi verlangt weiterhin das geräteeigene Entkalkungsprogramm und das vorherige Entfernen des Filters. Philips gibt für kompatible AquaClean-Maschinen eine eigene, an Bedingungen geknüpfte Aussage. Details stehen im Ratgeber „Wasserfilter ja oder nein“.";
    }
    if (key === "mittel") {
      return "Im mittleren Härtebereich kann ein herstellereigener Tankfilter sinnvoll sein, ist aber keine Pflicht. Prüfe, ob dein Modell überhaupt eine Aufnahme hat, und aktiviere den Filter im Menü, falls du einen einsetzt.";
    }
    return "Bei weichem Wasser ist ein Enthärterfilter oft verzichtbar. Manche Filter verbessern dennoch Geschmack und Geruch (Chlor). Folge der Kompatibilitätsliste deines Herstellers.";
  }

  function render(mmol, note) {
    var v = fromMmol(mmol);
    var key = rangeFromMmol(mmol);
    var range = RANGE[key];
    var box = document.getElementById("rechner-ergebnis");
    var setting = settingGuidance(key, v.dh);
    box.hidden = false;
    box.innerHTML =
      '<p class="range-pill ' + range.cls + '">Härtebereich ' + range.label + "</p>" +
      "<h3 class=\"result-title\">Dein Wasser gilt nach dem WRMG als " + range.label + ".</h3>" +
      "<p>Gesetzliche Angabe: " + range.summary + ". " + (note || "") + "</p>" +
      '<dl class="conversions">' +
        "<div><dt>°dH</dt><dd>" + fmt(v.dh, 1) + "</dd></div>" +
        "<div><dt>mmol/l</dt><dd>" + fmt(v.mmol, 2) + "</dd></div>" +
        "<div><dt>°fH</dt><dd>" + fmt(v.fh, 1) + "</dd></div>" +
        "<div><dt>ppm / mg/l</dt><dd>" + fmt(v.ppm, 0) + "</dd></div>" +
      "</dl>" +
      '<dl class="hint-list">' +
        "<div><dt>Einstellung am Kaffeevollautomaten</dt><dd>" + setting.join(" ") + "</dd></div>" +
        "<div><dt>Entkalkungsintervall</dt><dd>" + intervalGuidance(key) + "</dd></div>" +
        "<div><dt>Filter im Wassertank</dt><dd>" + filterGuidance(key, v.dh) + "</dd></div>" +
      "</dl>" +
      '<p class="calc-utility">Den verbindlichen Wert für deinen Hausanschluss erfährst du beim örtlichen Wasserversorger. Er muss den Härtebereich mindestens einmal jährlich mitteilen (§ 9 WRMG). Schau auf die Wasserrechnung oder suche nach „Trinkwasseranalyse“ und dem Namen deiner Gemeinde. In großen Städten kann die Härte je nach Versorgungszone schwanken.</p>' +
      '<p class="calc-disclaimer"><strong>Nur eine Orientierung.</strong> Der Rechner ersetzt weder eine Messung am Hahn noch die Bedienungsanleitung. Folgen der Pflege immer der Anleitung und den Sicherheitshinweisen deines Geräts.</p>';
  }

  function init() {
    var form = document.getElementById("haerte-rechner");
    if (!form) return;
    var valueEl = document.getElementById("haerte-wert");
    var unitEl = document.getElementById("haerte-einheit");
    var stripEl = document.getElementById("haerte-streifen");

    function run(event) {
      if (event) event.preventDefault();
      var strip = stripEl.value;
      var unit = unitEl.value;
      var raw = parseFloat(String(valueEl.value).replace(",", "."));
      var mmol;
      var note = "";
      if (strip && STRIP_DH[strip]) {
        mmol = STRIP_DH[strip] * MMOL_PER_DH;
        note = "Für die grobe Streifenwahl verwenden wir nur einen typischen Beispielwert innerhalb des Bereichs, keine Messung.";
      } else if (!isFinite(raw) || raw < 0) {
        render(0, "Bitte einen Wert ab 0 eingeben.");
        return;
      } else {
        mmol = toMmol(raw, unit);
      }
      render(mmol, note);
    }

    form.addEventListener("submit", run);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
