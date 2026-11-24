#!/usr/bin/env python3
"""Erzeugt den Fragebogen (HTML, druckoptimiert) sowie Codebuch und Eingabevorlage (CSV).

Inhalte werden ausschließlich in SECTIONS gepflegt; danach `python3 generate.py` ausführen.
"""
import csv
import html
from pathlib import Path

OUT = Path(__file__).parent

# ---------------------------------------------------------------------------
# Fragebogen-Definition
#   type: single  -> eine Antwort (○)
#         multi   -> Mehrfachnennung (□)
#         grid    -> Matrix, je Zeile eine Antwort, gleiche Spalten
#         params  -> Matrix, je Zeile eigene Antwortoptionen, je Zeile eine Antwort
#         text    -> Freitext
#   "other": True hängt "Andere: ____" an
# ---------------------------------------------------------------------------

TV = ["< 5", "5–6", "6–7", "7–8", "8–10", "> 10", "kein fester Zielwert"]

SECTIONS = [
    ("A", "Angaben zum Zentrum", [
        dict(id="A1", type="single", text="Land", options=["Deutschland", "Österreich", "Schweiz"], cols=3),
        dict(id="A2", type="single", text="Art der Klinik",
             options=["Universitätsklinikum", "Herzzentrum (nicht universitär)", "Sonstiges Krankenhaus"], cols=3),
        dict(id="A3", type="single", text="Anzahl kinderherzchirurgischer Operationen mit Herz-Lungen-Maschine pro Jahr",
             options=["< 100", "100–199", "200–299", "300–399", "≥ 400"], cols=5),
        dict(id="A4", type="single", text="Anzahl der Intensivbetten, auf denen herzoperierte Kinder versorgt werden",
             options=["≤ 6", "7–10", "11–15", "> 15"], cols=4),
        dict(id="A5", type="single", text="Organisationsform der Station",
             options=["Eigenständige kinderkardiologische Intensivstation",
                      "Interdisziplinäre pädiatrische Intensivstation",
                      "Herzchirurgische Intensivstation (Kinder und Erwachsene)"], cols=1, other=True),
        dict(id="A6", type="multi", text="Fachrichtung der ärztlichen Leitung der Station",
             options=["Kinderkardiologie", "Pädiatrische Intensivmedizin", "Anästhesiologie", "Herzchirurgie", "Neonatologie"],
             cols=3),
        dict(id="A7", type="single", text="Ihre Funktion",
             options=["Leitung / Chefärzt:in", "Oberärzt:in", "Fachärzt:in", "Ärzt:in in Weiterbildung"], cols=2),
        dict(id="A8", type="multi", text="Für welche Bereiche existieren auf Ihrer Station schriftliche Standards (SOPs)?",
             options=["Beatmung", "Analgosedierung", "Weaning / Extubation", "NIV / High-Flow", "Katecholamintherapie",
                      "Flüssigkeit / Diuretika", "Kostaufbau / Ernährung", "Keine"], cols=3),
    ]),
    ("B", "Beatmung", [
        dict(id="B1", type="single", text="Wie häufig werden Patient:innen bereits im OP-Saal extubiert (Fast-Track)?",
             options=["Routinemäßig (> 50 %)", "Bei ausgewählten Eingriffen (10–50 %)", "Selten (< 10 %)", "Nie"], cols=2),
        dict(id="B2", type="grid", text="Primärer Beatmungsmodus nach Aufnahme auf die Intensivstation",
             note="je Altersgruppe eine Antwort",
             rows=[("ng", "Neugeborene / Säuglinge (< 1 Jahr)"), ("ki", "Kinder (≥ 1 Jahr)")],
             cols=["Druckkontrolliert (PCV / PC-SIMV)", "Volumenkontrolliert (VCV)",
                   "Druckreguliert-volumen­kontrolliert (PRVC, Autoflow, Volumengarantie)",
                   "Druckunterstützt (CPAP + ASB / PSV)", "Adaptiv (ASV, NAVA)", "HFOV"]),
        dict(id="B3", type="params",
             text="Typische Einstellungen und Zielwerte bei kontrollierter Beatmung",
             note="Standardpatient, unkomplizierter Verlauf; je Zeile eine Antwort",
             rows=[
                 ("peep", "PEEP (cmH₂O)", ["≤ 3", "4–5", "6–7", "≥ 8"]),
                 ("pmax", "Obergrenze Inspirations-/Plateaudruck (cmH₂O)", ["≤ 20", "21–25", "26–30", "> 30", "keine feste Grenze"]),
                 ("tvng", "Tidalvolumen Neugeborene / Säuglinge (ml/kg)", TV),
                 ("tvki", "Tidalvolumen Kinder ≥ 1 Jahr (ml/kg)", TV),
                 ("kg", "Bezugsgewicht für ml/kg-Angaben", ["aktuelles Körpergewicht", "Idealgewicht (nach Größe)", "nicht festgelegt"]),
                 ("spo2b", "Ziel-SpO₂ biventrikulär (%)", ["≥ 95", "92–94", "88–91", "nicht festgelegt"]),
                 ("pco2", "Ziel-paCO₂ biventrikulär (mmHg)", ["< 35", "35–45", "45–55", "nicht festgelegt"]),
                 ("spo2", "Ziel-SpO₂ bei Parallelkreislauf, z. B. Shunt/Norwood (%)", ["70–75", "75–80", "80–85", "> 85"]),
             ]),
        dict(id="B4", type="single", text="Werden Rekrutierungsmanöver durchgeführt?",
             options=["Routinemäßig (z. B. nach Absaugen/Diskonnektion)", "Nur bei Atelektasen / Oxygenierungsstörung", "Nie"], cols=3),
        dict(id="B5", type="multi", text="Besonderheiten nach Glenn- oder Fontan-Operation",
             options=["Frühestmögliche Extubation als Priorität", "PEEP ≤ 5 cmH₂O", "Niedriger Mitteldruck / kurze Inspirationszeit",
                      "Permissive Hyperkapnie (nach Glenn)", "Kein abweichendes Vorgehen"], cols=2),
        dict(id="B6", type="multi", text="Therapie bei pulmonaler Hypertonie / PH-Krise",
             options=["iNO", "Sildenafil i. v.", "Sildenafil enteral", "Iloprost inhalativ", "Bosentan / Macitentan",
                      "Vertiefung der Sedierung / Relaxierung", "Alkalisierung / Hyperventilation"], cols=3, other=True),
    ]),
    ("C", "Analgesie und Sedierung", [
        dict(id="C1", type="single", text="Primäres Opioid zur kontinuierlichen Analgesie unter Beatmung",
             options=["Morphin", "Fentanyl", "Sufentanil", "Remifentanil", "Piritramid", "Kein kontinuierliches Opioid"], cols=3),
        dict(id="C2", type="single", text="Primäres Sedativum unter Beatmung",
             options=["Midazolam", "Dexmedetomidin", "Clonidin", "Propofol", "(Es-)Ketamin",
                      "Inhalativ (Iso-/Sevofluran)", "Keine kontinuierliche Sedierung"], cols=4),
        dict(id="C3", type="multi", text="Routinemäßig eingesetzte Nicht-Opioid-Analgetika",
             options=["Paracetamol", "Metamizol", "Ibuprofen", "Keine"], cols=4),
        dict(id="C4", type="multi", text="Eingesetzte Scores (Analgesie, Sedierung, Entzug, Delir)",
             options=["COMFORT-B", "KUSS", "FLACC", "NRS / VAS", "WAT-1", "SOS / SOS-PD", "CAPD", "Keine"], cols=4, other=True),
        dict(id="C5", type="single", text="Steuerung der Analgosedierung",
             options=["Pflegegeführtes Protokoll mit Zielscore", "Ärztlich, mit Zielscore", "Ärztlich, ohne festen Zielscore"], cols=3),
        dict(id="C6", type="single", text="Ab welcher Dauer der Analgosedierung wird standardisiert ausgeschlichen?",
             options=["≤ 3 Tage", "4–5 Tage", "> 5 Tage", "Nicht standardisiert"], cols=4),
    ]),
    ("D", "Weaning und Extubation", [
        dict(id="D1", type="grid", text="Typischer Extubationszeitpunkt nach unkompliziertem Verlauf",
             note="je Eingriff eine Antwort",
             rows=[("vsd", "VSD-Verschluss (Säugling)"), ("tof", "Fallot-Korrektur"), ("aso", "Arterielle Switch-OP (Neugeborenes)"),
                   ("glenn", "Glenn-Anastomose"), ("fontan", "Fontan-Komplettierung"), ("norw", "Norwood-OP")],
             cols=["im OP", "< 6 h", "6–24 h", "24–72 h", "> 72 h"]),
        dict(id="D2", type="single", text="Bevorzugte Weaning-Strategie",
             options=["Schrittweise Reduktion im druckunterstützten Modus (CPAP + ASB)", "Reduktion der SIMV-Frequenz",
                      "Automatisiertes Weaning (z. B. ASV, SmartCare, NAVA)", "Direkte Extubation aus kontrollierter Beatmung"], cols=2),
        dict(id="D3", type="single", text="Wird vor der Extubation ein Spontanatmungsversuch (SBT) durchgeführt?",
             options=["Ja, standardisiert", "Ja, nicht standardisiert", "Nein"], cols=3),
        dict(id="D4", type="multi", text="Regelmäßig angewandte Extubationskriterien",
             options=["FiO₂ ≤ 0,4", "PEEP ≤ 5 cmH₂O", "ASB / ΔP ≤ 10 cmH₂O", "Tubusleckage (Cuff-Leak-Test)", "Laktat normalisiert",
                      "Niedrig dosierte / keine Katecholamine", "Ausreichende Vigilanz / Schutzreflexe", "Kein fester Kriterienkatalog"], cols=2),
        dict(id="D5", type="single", text="Prophylaktische Kortikosteroide vor Extubation",
             options=["Routinemäßig", "Nur bei Risikofaktoren (z. B. lange Beatmung, Stridor)", "Nie"], cols=3),
        dict(id="D6", type="single", text="Bis zu welcher Adrenalindosis wird extubiert?",
             options=["Nur ohne Adrenalin", "≤ 0,05 µg/kg/min", "≤ 0,1 µg/kg/min", "Keine feste Grenze"], cols=4),
    ]),
    ("E", "Nicht-invasive Atemunterstützung (NIV / High-Flow)", [
        dict(id="E1", type="single", text="Atemunterstützung unmittelbar nach Extubation (Standard)",
             options=["Routinemäßig High-Flow (HFNC)", "Routinemäßig NIV / CPAP", "Nur bei klinischem Bedarf", "Low-Flow-Sauerstoff"], cols=2),
        dict(id="E2", type="single", text="Typischer HFNC-Flow bei Säuglingen",
             options=["< 1 l/kg/min", "1–2 l/kg/min", "> 2 l/kg/min", "Fester Flow unabhängig vom Gewicht"], cols=4),
        dict(id="E3", type="multi", text="Eingesetzte NIV-Verfahren",
             options=["CPAP", "NIPPV / BiPAP", "NIV-NAVA", "Helm", "Keine NIV"], cols=5),
        dict(id="E4", type="multi", text="Sedierung unter NIV",
             options=["Dexmedetomidin", "Clonidin", "Chloralhydrat", "Midazolam", "Keine"], cols=5),
    ]),
    ("F", "Hämodynamik und Katecholamine", [
        dict(id="F1", type="multi", text="Welche Substanzen laufen beim Standardpatienten routinemäßig bereits ab Abgang von der HLM?",
             options=["Milrinon", "Adrenalin", "Dobutamin", "Dopamin", "Noradrenalin", "Levosimendan", "Keine routinemäßig"], cols=4),
        dict(id="F2", type="single", text="Erste Eskalation bei Low-Cardiac-Output-Syndrom",
             options=["Adrenalin", "Milrinon (Beginn/Steigerung)", "Dobutamin", "Levosimendan", "Dopamin"], cols=5),
        dict(id="F3", type="multi", text="Eingesetzt bei Vasoplegie",
             options=["Noradrenalin", "Vasopressin", "Terlipressin", "Hydrocortison", "Methylenblau"], cols=5),
        dict(id="F4", type="multi", text="Routinemäßiges hämodynamisches Monitoring (über Standardmonitoring hinaus)",
             options=["NIRS zerebral", "NIRS somatisch / renal", "Laktat seriell", "ScvO₂", "Linksatrialer Druck",
                      "Transpulmonale Thermodilution (PiCCO)", "Echokardiographie (bettseitig, regelmäßig)"], cols=3),
        dict(id="F5", type="multi", text="Erstlinientherapie bei junktionaler ektoper Tachykardie (JET)",
             options=["Kühlung", "Reduktion von Katecholaminen", "Atriales Pacing", "Amiodaron", "Dexmedetomidin", "Esmolol / Landiolol",
                      "Magnesium"], cols=4),
    ]),
    ("G", "Flüssigkeit und Diuretika", [
        dict(id="G1", type="single", text="Flüssigkeitszufuhr am OP-Tag (Anteil des Erhaltungsbedarfs)",
             options=["≤ 50 %", "51–75 %", "76–100 %", "Nicht standardisiert"], cols=4),
        dict(id="G2", type="single", text="Beginn der Diuretikatherapie (Standardpatient)",
             options=["OP-Tag", "1. postoperativer Tag", "≥ 2. postoperativer Tag", "Nur nach Bedarf"], cols=4),
        dict(id="G3", type="single", text="Bevorzugte Applikation von Furosemid",
             options=["Intermittierende Boli", "Kontinuierliche Infusion", "Kontinuierlich, nach initialen Boli"], cols=3),
        dict(id="G4", type="multi", text="Zusätzlich eingesetzte Diuretika",
             options=["Hydrochlorothiazid", "Spironolacton", "Torasemid", "Etacrynsäure", "Acetazolamid", "Theophyllin"], cols=3),
        dict(id="G5", type="single", text="Intraoperative Anlage eines Peritonealdialysekatheters bei Neugeborenen mit komplexen Eingriffen",
             options=["Routinemäßig", "Bei ausgewählten Patient:innen", "Nie"], cols=3),
    ]),
    ("H", "Kostaufbau und Ernährung", [
        dict(id="H1", type="single", text="Beginn der enteralen Ernährung bei beatmeten, stabilen Patient:innen",
             options=["≤ 24 h postoperativ", "24–48 h postoperativ", "> 48 h postoperativ", "Erst nach Extubation"], cols=4),
        dict(id="H2", type="single", text="Kostaufbau nach Extubation",
             options=["Nach schriftlichem Schema", "Individuell, ohne Schema"], cols=2),
        dict(id="H3", type="single", text="Zielkalorien für Säuglinge in der Rekonvaleszenz (kcal/kg/d)",
             options=["< 100", "100–120", "121–150", "> 150", "Nicht festgelegt"], cols=5),
        dict(id="H4", type="single", text="Beginn der parenteralen Ernährung bei unzureichendem enteralem Aufbau",
             options=["Ab 1. postoperativem Tag", "Ab 3. Tag", "Ab 5.–7. Tag", "Nicht standardisiert"], cols=4),
        dict(id="H5", type="single", text="Enterale Ernährung präoperativ bei duktusabhängigem Systemkreislauf (unter Prostaglandin)",
             options=["Nahrungskarenz", "Trophische Ernährung", "Volle enterale Ernährung"], cols=3),
        dict(id="H6", type="multi", text="Routinemäßige Maßnahmen zur Ernährungsoptimierung",
             options=["Anreicherung von Muttermilch / Formula", "Hochkalorische Spezialnahrung", "Ernährungsberatung / Diätassistenz",
                      "Logopädie / Schluckdiagnostik", "Frühzeitige Magensonde für die Entlassung"], cols=2),
        dict(id="H7", type="multi", text="Erstmaßnahmen bei Chylothorax",
             options=["MCT-Diät", "Nahrungskarenz + parenterale Ernährung", "Octreotid", "Steroide"], cols=4),
    ]),
    ("I", "Weitere Therapiestandards", [
        dict(id="I1", type="single", text="Dauer der perioperativen Antibiotikaprophylaxe (geschlossener Thorax)",
             options=["≤ 24 h", "24–48 h", "> 48 h", "Bis Entfernung der Drainagen"], cols=4),
        dict(id="I2", type="params", text="Hämoglobin-Transfusionsschwelle bei stabilen Patient:innen (g/dl)",
             note="je Zeile eine Antwort",
             rows=[("biv", "Biventrikuläre Zirkulation", ["< 7", "7–8", "8–10", "> 10", "nicht festgelegt"]),
                   ("zyan", "Zyanotische / univentrikuläre Zirkulation", ["< 10", "10–12", "12–14", "> 14", "nicht festgelegt"])]),
        dict(id="I3", type="single", text="Stressulkusprophylaxe",
             options=["Routinemäßig bei allen", "Nur bei Risikofaktoren", "Keine"], cols=3),
        dict(id="I4", type="multi", text="Antikoagulation nach aortopulmonalem Shunt",
             options=["Unfraktioniertes Heparin", "Niedermolekulares Heparin", "Acetylsalicylsäure", "Clopidogrel"], cols=4),
    ]),
    ("J", "Abschluss", [
        dict(id="J1", type="text", text="Anmerkungen oder Besonderheiten Ihres Zentrums", lines=3),
        dict(id="J2", type="single", text="Möchten Sie die Ergebnisse der Umfrage erhalten?",
             options=["Ja (bitte E-Mail-Adresse unten angeben)", "Nein"], cols=2),
    ]),
]

# ---------------------------------------------------------------------------
# HTML
# ---------------------------------------------------------------------------
e = html.escape


def opt(kind, code, label, line=False):
    box = "box" if kind == "multi" else "circ"
    lbl = e(label) + (' <span class="fill"></span>' if line else "")
    return f'<span class="o"><span class="{box}"></span><span class="lbl">{lbl}<sup>{code}</sup></span></span>'


def render_q(q):
    hint = {"multi": "Mehrfachnennung möglich", "single": "eine Antwort"}.get(q["type"], q.get("note", ""))
    head = f'<div class="qh"><span class="qid">{q["id"]}</span><span class="qt">{e(q["text"])}' \
           f'{f" <em>({e(hint)})</em>" if hint else ""}</span></div>'
    t = q["type"]
    if t in ("single", "multi"):
        opts = list(q["options"])
        items = [opt(t, i + 1, o) for i, o in enumerate(opts)]
        if q.get("other"):
            items.append(opt(t, len(opts) + 1, "Andere:", line=True))
        body = f'<div class="opts" style="--c:{q.get("cols", 3)}">{"".join(items)}</div>'
    elif t == "grid":
        ths = "".join(f"<th>{e(c)}<sup>{i + 1}</sup></th>" for i, c in enumerate(q["cols"]))
        trs = "".join(
            f'<tr><td class="rl">{e(lbl)}</td>' + '<td><span class="circ"></span></td>' * len(q["cols"]) + "</tr>"
            for _, lbl in q["rows"])
        body = f'<table class="grid"><thead><tr><th></th>{ths}</tr></thead><tbody>{trs}</tbody></table>'
    elif t == "params":
        trs = "".join(
            f'<tr><td class="rl">{e(lbl)}</td><td><div class="inl">'
            + "".join(opt("single", i + 1, o) for i, o in enumerate(opts)) + "</div></td></tr>"
            for _, lbl, opts in q["rows"])
        body = f'<table class="params"><tbody>{trs}</tbody></table>'
    else:
        body = '<div class="lines">' + '<div class="ln"></div>' * q.get("lines", 2) + "</div>"
    return f'<div class="q">{head}{body}</div>'


sections_html = "".join(
    f'<section><h2><span class="sl">{letter}</span>{e(title)}</h2>{"".join(render_q(q) for q in qs)}</section>'
    for letter, title, qs in SECTIONS)

n_items = sum(len(qs) for _, _, qs in SECTIONS)

CSS = r"""
:root{--ink:#1d2733;--muted:#5d6b7a;--line:#b9c3cf;--soft:#eef2f6;--accent:#1f4e79;--bg:#e9edf1;--paper:#fff}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#1b1f24}}
:root[data-theme="dark"]{--bg:#1b1f24}
*{box-sizing:border-box}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{margin:0;background:var(--bg);color:var(--ink);font:9.4pt/1.32 "Segoe UI","Helvetica Neue",Arial,sans-serif}
.sheet{max-width:210mm;margin:24px auto;background:var(--paper);padding:14mm 15mm;box-shadow:0 2px 18px rgba(0,0,0,.15)}
.toolbar{max-width:210mm;margin:16px auto 0;display:flex;justify-content:flex-end;gap:8px;padding:0 16px}
.toolbar button{font:inherit;padding:8px 14px;border:0;border-radius:6px;background:var(--accent);color:#fff;cursor:pointer}
header.top{border-bottom:2.5px solid var(--accent);padding-bottom:7px;margin-bottom:10px;display:flex;justify-content:space-between;gap:16px;align-items:flex-end}
header.top .kicker{font-size:8pt;letter-spacing:.08em;text-transform:uppercase;color:var(--accent);font-weight:600}
h1{font-size:15.5pt;line-height:1.2;margin:3px 0 0;font-weight:650}
.sub{color:var(--muted);font-size:9pt;margin-top:2px}
.idbox{border:1px solid var(--line);padding:5px 8px;font-size:8pt;color:var(--muted);min-width:42mm;text-align:left}
.idbox .ln{margin-top:9px}
.intro{display:grid;grid-template-columns:1.35fr 1fr;gap:12px;margin-bottom:8px}
.intro p{margin:0 0 5px}
.panel{background:var(--soft);border-left:3px solid var(--accent);padding:7px 10px;font-size:8.6pt}
.panel b{color:var(--accent)}
.legend{display:flex;gap:16px;margin-top:4px;flex-wrap:wrap}
.ph{background:#fff6d6;padding:0 3px;border-radius:2px}
h2{font-size:10.5pt;margin:9px 0 4px;padding:3px 0;color:var(--accent);border-bottom:1px solid var(--line);display:flex;align-items:center;gap:8px;break-after:avoid}
.sl{display:inline-grid;place-items:center;width:17px;height:17px;background:var(--accent);color:#fff;border-radius:3px;font-size:9pt}
.q{padding:3px 0 4px;border-bottom:1px dotted #d3dae2;break-inside:avoid}
.qh{display:flex;gap:7px;margin-bottom:3px}
.qid{font-weight:700;color:var(--accent);min-width:22px}
.qt{font-weight:600}
.qt em{font-weight:400;font-style:normal;color:var(--muted);font-size:8pt}
.opts{display:grid;grid-template-columns:repeat(var(--c),minmax(0,1fr));gap:2px 12px;padding-left:29px}
.o{display:inline-flex;align-items:flex-start;gap:5px;min-width:0}
.lbl{flex:0 1 auto}
.box,.circ{flex:0 0 auto;display:inline-block;width:10px;height:10px;border:1.2px solid var(--ink);margin-top:2.5px;background:#fff}
.circ{border-radius:50%}
sup{font-size:6pt;color:#98a4b1;margin-left:1px;line-height:1;vertical-align:top;position:relative;top:1px}
.fill{display:inline-block;width:32mm;border-bottom:1px solid var(--ink);height:9px}
table{border-collapse:collapse;width:calc(100% - 29px);margin-left:29px}
.grid th{font-weight:500;font-size:7.8pt;color:var(--muted);padding:2px 4px 4px;vertical-align:bottom;text-align:center;line-height:1.2}
.grid td{text-align:center;padding:3px 4px;border-top:1px solid #e2e7ed}
.grid td.rl,.params td.rl{text-align:left;width:34%;padding-right:8px}
.grid tbody tr:nth-child(odd) td,.params tbody tr:nth-child(odd) td{background:#f7f9fb}
.params td{padding:3px 4px;border-top:1px solid #e2e7ed;vertical-align:top}
.params td.rl{width:38%}
.inl{display:flex;flex-wrap:wrap;gap:2px 14px}
.lines{padding-left:29px}
.ln{border-bottom:1px solid var(--line);height:20px}
footer.end{margin-top:12px;display:grid;grid-template-columns:1fr 1fr;gap:12px;font-size:8.6pt}
.thanks{margin-top:10px;text-align:center;color:var(--accent);font-weight:600}
@page{size:A4;margin:12mm 13mm 14mm;
  @bottom-left{content:"PCICU-Therapiestandards DACH · Umfrage";font:7pt Arial,sans-serif;color:#8090a0}
  @bottom-right{content:"Seite " counter(page) " von " counter(pages);font:7pt Arial,sans-serif;color:#8090a0}}
@media print{body{background:#fff}.sheet{box-shadow:none;margin:0;padding:0;max-width:none}.toolbar{display:none}}
@media (max-width:720px){.sheet{padding:16px;margin:0}.intro,footer.end{grid-template-columns:1fr}
  .opts{grid-template-columns:1fr 1fr}.opts,.lines{padding-left:0}table{width:100%;margin-left:0}
  .grid{display:block;overflow-x:auto}header.top{flex-direction:column;align-items:stretch}}
"""

PAGE = f"""<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>PCICU-Therapiestandards Umfrage</title>
<style>{CSS}</style>
</head>
<body>
<div class="toolbar"><button onclick="window.print()">Drucken / als PDF speichern</button></div>
<main class="sheet">
<header class="top">
  <div>
    <div class="kicker">Multizentrische Umfrage · Deutschland · Österreich · Schweiz</div>
    <h1>Therapiestandards in der postoperativen kinderkardiologischen Intensivmedizin</h1>
    <div class="sub">Erhebung der Versorgungspraxis an kinderkardiologischen Intensivstationen im deutschsprachigen Raum</div>
  </div>
  <div class="idbox">Bogen-Nr. (wird intern vergeben)<div class="ln"></div></div>
</header>

<div class="intro">
  <div>
    <p>Liebe Kolleginnen und Kollegen,</p>
    <p>die postoperative Intensivtherapie herzoperierter Kinder ist zwischen den Zentren in vielen Bereichen kaum standardisiert und die Evidenzlage ist begrenzt. Mit dieser kurzen Umfrage möchten wir die <b>aktuelle Versorgungspraxis</b> an den kinderkardiologischen Intensivstationen im DACH-Raum abbilden: von der Beatmung über die Analgosedierung und Kreislauftherapie bis zum Kostaufbau. Die Ergebnisse sollen als Grundlage für den fachlichen Austausch und mögliche gemeinsame Standards dienen.</p>
    <p>Die Bearbeitung dauert etwa <b>10–12 Minuten</b>. Vielen Dank für Ihre Unterstützung!</p>
    <p><span class="ph">[Name, Titel]</span> · <span class="ph">[Klinik / Abteilung]</span> · <span class="ph">[Kontakt]</span></p>
  </div>
  <div class="panel">
    <p><b>Hinweise zum Ausfüllen</b></p>
    <p>Bitte geben Sie den <b>Standard Ihrer Station</b> an, nicht Ihre persönliche Präferenz. Pro Zentrum bitte nur <b>einen</b> Bogen.</p>
    <p><b>Referenzsituation</b>, sofern nicht anders angegeben: postoperative Versorgung nach Herzoperation mit Herz-Lungen-Maschine bei unkompliziertem Verlauf.</p>
    <div class="legend"><span class="o"><span class="circ"></span>eine Antwort</span><span class="o"><span class="box"></span>Mehrfachnennung</span></div>
    <p style="margin-top:6px"><b>Rücksendung</b> bis <span class="ph">[Datum]</span> per Scan an <span class="ph">[E-Mail]</span>, per Fax an <span class="ph">[Fax]</span> oder per Post.</p>
    <p style="margin:0">Alle Angaben werden vertraulich behandelt und ausschließlich <b>anonymisiert</b> ausgewertet. Die Angabe des Zentrums ist freiwillig.</p>
  </div>
</div>

{sections_html}

<footer class="end">
  <div><b>Zentrum (freiwillig):</b><div class="ln"></div></div>
  <div><b>E-Mail für Ergebnisse (optional):</b><div class="ln"></div></div>
</footer>
<div class="thanks">Herzlichen Dank für Ihre Teilnahme!</div>
</main>
</body>
</html>
"""

(OUT / "fragebogen.html").write_text(PAGE, encoding="utf-8")

# ---------------------------------------------------------------------------
# Codebuch + Eingabevorlage
# ---------------------------------------------------------------------------
code_rows, variables = [], ["bogen_nr"]
for letter, title, qs in SECTIONS:
    for q in qs:
        t = q["type"]
        if t == "single":
            opts = q["options"] + (["Andere (Freitext)"] if q.get("other") else [])
            variables.append(q["id"])
            code_rows.append([q["id"], title, q["text"], "Einfachauswahl",
                              "; ".join(f"{i + 1}={o}" for i, o in enumerate(opts)) + "; 99=fehlend"])
            if q.get("other"):
                variables.append(q["id"] + "_txt")
                code_rows.append([q["id"] + "_txt", title, q["text"] + " – Andere", "Freitext", ""])
        elif t == "multi":
            opts = q["options"] + (["Andere"] if q.get("other") else [])
            for i, o in enumerate(opts):
                v = f'{q["id"]}_{i + 1}'
                variables.append(v)
                code_rows.append([v, title, f'{q["text"]}: {o}', "Mehrfachauswahl", "0=nicht angekreuzt; 1=angekreuzt"])
            if q.get("other"):
                variables.append(q["id"] + "_txt")
                code_rows.append([q["id"] + "_txt", title, q["text"] + " – Andere", "Freitext", ""])
        elif t == "grid":
            for rid, lbl in q["rows"]:
                v = f'{q["id"]}_{rid}'
                variables.append(v)
                code_rows.append([v, title, f'{q["text"]}: {lbl}', "Einfachauswahl",
                                  "; ".join(f"{i + 1}={c}" for i, c in enumerate(q["cols"])) + "; 99=fehlend"])
        elif t == "params":
            for rid, lbl, opts in q["rows"]:
                v = f'{q["id"]}_{rid}'
                variables.append(v)
                code_rows.append([v, title, f'{q["text"]}: {lbl}', "Einfachauswahl",
                                  "; ".join(f"{i + 1}={o}" for i, o in enumerate(opts)) + "; 99=fehlend"])
        else:
            variables.append(q["id"])
            code_rows.append([q["id"], title, q["text"], "Freitext", ""])
variables += ["zentrum", "email"]
code_rows += [["zentrum", "Abschluss", "Zentrum (freiwillig)", "Freitext", ""],
              ["email", "Abschluss", "E-Mail für Ergebnisse", "Freitext", ""]]

with open(OUT / "codebuch.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(["Variable", "Bereich", "Frage / Item", "Typ", "Codierung"])
    w.writerows(code_rows)

with open(OUT / "dateneingabe.csv", "w", newline="", encoding="utf-8-sig") as f:
    csv.writer(f, delimiter=";").writerow(variables)

print(f"{n_items} Fragen, {len(variables)} Variablen")
