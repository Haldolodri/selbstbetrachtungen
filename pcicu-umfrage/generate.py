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
             options=["Chefarzt/-ärztin, Leitung", "Oberarzt/-ärztin", "Facharzt/-ärztin", "Assistenzarzt/-ärztin"], cols=2),
        dict(id="A8", type="multi", text="Für welche Bereiche existieren auf Ihrer Station schriftliche Standards (SOPs)?",
             options=["Beatmung", "Analgosedierung", "Weaning / Extubation", "NIV / High-Flow", "Katecholamintherapie",
                      "Flüssigkeit / Diuretika", "Kostaufbau / Ernährung", "Keine"], cols=3),
    ]),
    ("B", "Beatmung", [
        dict(id="B1", type="single", text="Wie häufig wird bereits im OP-Saal extubiert (Fast-Track)?",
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
                 ("peep", "PEEP (cmH2O)", ["≤ 3", "4–5", "6–7", "≥ 8"]),
                 ("pmax", "Obergrenze Inspirations-/Plateaudruck (cmH2O)", ["≤ 20", "21–25", "26–30", "> 30", "keine feste Grenze"]),
                 ("tvng", "Tidalvolumen Neugeborene / Säuglinge (ml/kg)", TV),
                 ("tvki", "Tidalvolumen Kinder ≥ 1 Jahr (ml/kg)", TV),
                 ("kg", "Bezugsgewicht für ml/kg-Angaben", ["aktuelles Körpergewicht", "Idealgewicht (nach Größe)", "nicht festgelegt"]),
                 ("spo2b", "Ziel-SpO2 biventrikulär (%)", ["≥ 95", "92–94", "88–91", "nicht festgelegt"]),
                 ("pco2", "Ziel-paCO2 biventrikulär (mmHg)", ["< 35", "35–45", "45–55", "nicht festgelegt"]),
                 ("spo2", "Ziel-SpO2 bei Parallelkreislauf, z. B. Shunt/Norwood (%)", ["70–75", "75–80", "80–85", "> 85"]),
             ]),
        dict(id="B4", type="single", text="Werden Rekrutierungsmanöver durchgeführt?",
             options=["Routinemäßig (z. B. nach Absaugen/Diskonnektion)", "Nur bei Atelektasen / Oxygenierungsstörung", "Nie"], cols=3),
        dict(id="B5", type="multi", text="Besonderheiten nach Glenn- oder Fontan-Operation",
             options=["Frühestmögliche Extubation als Priorität", "PEEP ≤ 5 cmH2O", "Niedriger Mitteldruck / kurze Inspirationszeit",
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
             options=["FiO2 ≤ 0,4", "PEEP ≤ 5 cmH2O", "ASB / ΔP ≤ 10 cmH2O", "Tubusleckage (Cuff-Leak-Test)", "Laktat normalisiert",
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
             options=["NIRS zerebral", "NIRS somatisch / renal", "Laktat seriell", "ScvO2", "Linksatrialer Druck",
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
             options=["Routinemäßig", "Bei ausgewählten Patienten", "Nie"], cols=3),
    ]),
    ("H", "Kostaufbau und Ernährung", [
        dict(id="H1", type="single", text="Beginn der enteralen Ernährung bei beatmeten, stabilen Patienten",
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
        dict(id="I2", type="params", text="Hämoglobin-Transfusionsschwelle bei stabilen Patienten (g/dl)",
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

# Fragenummern 1.1, 1.2 … aus der Reihenfolge ableiten
for si, (_, _, qs) in enumerate(SECTIONS, 1):
    for qi, q in enumerate(qs, 1):
        q["nr"] = f"{si}.{qi}"
        q["var"] = f"F{si}_{qi}"


def opt(label, line=False):
    lbl = e(label) + (' <span class="fill"></span>' if line else "")
    return f'<span class="o"><span class="box"></span><span>{lbl}</span></span>'


def render_q(q):
    t = q["type"]
    hint = {"multi": "Mehrfachnennung möglich", "single": "bitte nur eine Antwort"}.get(t, q.get("note", ""))
    head = f'<div class="qh"><span class="qid">{q["nr"]}</span><span>{e(q["text"])}' \
           f'{f" <i>({e(hint)})</i>" if hint else ""}</span></div>'
    if t in ("single", "multi"):
        items = [opt(o) for o in q["options"]]
        if q.get("other"):
            items.append(opt("Andere:", line=True))
        body = f'<div class="opts" style="--c:{q.get("cols", 3)}">{"".join(items)}</div>'
    elif t == "grid":
        ths = "".join(f"<th>{e(c)}</th>" for c in q["cols"])
        trs = "".join(f'<tr><td class="rl">{e(lbl)}</td>' + '<td><span class="box"></span></td>' * len(q["cols"]) + "</tr>"
                      for _, lbl in q["rows"])
        body = f'<table class="grid"><thead><tr><th></th>{ths}</tr></thead><tbody>{trs}</tbody></table>'
    elif t == "params":
        trs = "".join(f'<tr><td class="rl">{e(lbl)}</td><td><div class="inl">' + "".join(opt(o) for o in opts) + "</div></td></tr>"
                      for _, lbl, opts in q["rows"])
        body = f'<table class="params"><tbody>{trs}</tbody></table>'
    else:
        body = '<div class="lines">' + '<div class="ln"></div>' * q.get("lines", 2) + "</div>"
    return f'<div class="q">{head}{body}</div>'


sections_html = "".join(
    f'<h2>{si}&nbsp;&nbsp;{e(title)}</h2>{"".join(render_q(q) for q in qs)}'
    for si, (_, title, qs) in enumerate(SECTIONS, 1))

n_items = sum(len(qs) for _, _, qs in SECTIONS)

CSS = r"""
*{box-sizing:border-box}
body{margin:0;background:#fff;color:#000;font:9.5pt/1.3 Arial,Helvetica,sans-serif}
.sheet{max-width:210mm;margin:0 auto;padding:14mm 15mm}
.head{display:flex;justify-content:space-between;font-size:8.5pt;border-bottom:1px solid #000;padding-bottom:3px;margin-bottom:14px}
h1{font-size:13.5pt;margin:0 0 2px}
.sub{font-size:10pt;margin-bottom:12px}
.letter p{margin:0 0 6px;text-align:justify}
.sig{margin-top:10px}
h2{font-size:10pt;margin:12px 0 3px;padding:2px 4px;background:#e4e4e4;break-after:avoid}
.q{padding:4px 0 3px;break-inside:avoid}
.qh{display:flex;gap:6px;margin-bottom:3px}
.qid{min-width:26px}
.qh i{font-size:8.5pt}
.opts{display:grid;grid-template-columns:repeat(var(--c),minmax(0,1fr));gap:1px 10px;padding-left:32px}
.o{display:inline-flex;align-items:flex-start;gap:5px}
.box{flex:0 0 auto;display:inline-block;width:9px;height:9px;border:1px solid #000;margin-top:2.5px}
.fill{display:inline-block;width:34mm;border-bottom:1px solid #000;height:9px}
table{border-collapse:collapse;width:calc(100% - 32px);margin:2px 0 0 32px}
td,th{border:1px solid #888;padding:2px 4px}
.grid th{font-weight:normal;font-size:8pt;text-align:center;vertical-align:bottom;line-height:1.15}
.grid td{text-align:center}
.grid td.rl,.params td.rl{text-align:left;width:36%}
.inl{display:flex;flex-wrap:wrap;gap:1px 12px}
.lines{padding-left:32px}
.ln{border-bottom:1px solid #000;height:20px}
.end{margin-top:14px}
.end .row{display:flex;gap:8px;align-items:flex-end;margin-bottom:8px}
.end .row .ln{flex:1}
@page{size:A4;margin:12mm 13mm 14mm;
  @bottom-left{content:"Umfrage Therapiestandards Kinderkardiologische Intensivmedizin, Version 1.0";font:7.5pt Arial,sans-serif}
  @bottom-right{content:"Seite " counter(page) " von " counter(pages);font:7.5pt Arial,sans-serif}}
@media print{.sheet{padding:0;max-width:none}}
@media (max-width:720px){.sheet{padding:16px}.opts{grid-template-columns:1fr 1fr;padding-left:0}
  table{width:100%;margin-left:0}.lines{padding-left:0}.grid{display:block;overflow-x:auto}}
"""

PAGE = f"""<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Fragebogen Therapiestandards</title>
<style>{CSS}</style>
</head>
<body>
<div class="sheet">
<div class="head"><span>[Klinik / Abteilung]</span><span>[Ort], im [Monat] 2026</span></div>

<h1>Fragebogen: Therapiestandards in der postoperativen kinderkardiologischen Intensivmedizin</h1>
<div class="sub">Umfrage an den kinderkardiologischen Intensivstationen in Deutschland, Österreich und der Schweiz</div>

<div class="letter">
<p>Sehr geehrte Kolleginnen und Kollegen,</p>
<p>mit dieser Umfrage möchten wir erfassen, wie herzoperierte Kinder auf den kinderkardiologischen Intensivstationen im deutschsprachigen Raum postoperativ behandelt werden. Für viele Bereiche, von der Beatmung bis zum Kostaufbau, gibt es kaum verbindliche Empfehlungen, und das Vorgehen unterscheidet sich von Zentrum zu Zentrum. Uns interessiert deshalb, wie es bei Ihnen gehandhabt wird.</p>
<p>Das Ausfüllen dauert etwa 10 Minuten. Bitte kreuzen Sie jeweils das übliche Vorgehen Ihrer Station an, nicht Ihre persönliche Präferenz, und schicken Sie pro Zentrum nur einen Bogen zurück. Wenn nicht anders angegeben, beziehen sich die Fragen auf einen Patienten nach Herzoperation mit Herz-Lungen-Maschine und unkompliziertem Verlauf.</p>
<p>Die Auswertung erfolgt anonym. Die Angabe Ihres Zentrums am Ende des Bogens ist freiwillig und dient nur dazu, Doppelantworten zu erkennen. Die Ergebnisse stellen wir Ihnen auf Wunsch gerne zur Verfügung.</p>
<p>Bitte senden Sie den ausgefüllten Bogen bis zum [Datum] eingescannt per E-Mail an [E-Mail-Adresse], per Fax an [Faxnummer] oder per Post an [Adresse].</p>
<p>Vielen Dank für Ihre Unterstützung!</p>
<p class="sig">Mit freundlichen kollegialen Grüßen<br><br>[Name]<br>[Funktion, Klinik]</p>
</div>

{sections_html}

<div class="end">
  <div class="row"><span>Zentrum (freiwillig):</span><div class="ln"></div></div>
  <div class="row"><span>E-Mail-Adresse für die Ergebnisse (optional):</span><div class="ln"></div></div>
  <p>Vielen Dank für Ihre Mitarbeit.</p>
</div>
</div>
</body>
</html>
"""

(OUT / "fragebogen.html").write_text(PAGE, encoding="utf-8")

# ---------------------------------------------------------------------------
# Codebuch + Eingabevorlage (Antwortcodes = Reihenfolge der Optionen auf dem Bogen, 1, 2, 3 …)
# ---------------------------------------------------------------------------
code_rows, variables = [], ["bogen_nr"]


def add(var, nr, title, text, typ, codes):
    variables.append(var)
    code_rows.append([var, nr, title, text, typ, codes])


for _, title, qs in SECTIONS:
    for q in qs:
        t, v, nr = q["type"], q["var"], q["nr"]
        if t == "single":
            opts = q["options"] + (["Andere (Freitext)"] if q.get("other") else [])
            add(v, nr, title, q["text"], "Einfachauswahl", "; ".join(f"{i + 1}={o}" for i, o in enumerate(opts)) + "; 99=fehlend")
            if q.get("other"):
                add(v + "_txt", nr, title, q["text"] + " – Andere", "Freitext", "")
        elif t == "multi":
            opts = q["options"] + (["Andere"] if q.get("other") else [])
            for i, o in enumerate(opts):
                add(f"{v}_{i + 1}", nr, title, f'{q["text"]}: {o}', "Mehrfachauswahl", "0=nicht angekreuzt; 1=angekreuzt")
            if q.get("other"):
                add(v + "_txt", nr, title, q["text"] + " – Andere", "Freitext", "")
        elif t == "grid":
            for rid, lbl in q["rows"]:
                add(f"{v}_{rid}", nr, title, f'{q["text"]}: {lbl}', "Einfachauswahl",
                    "; ".join(f"{i + 1}={c}" for i, c in enumerate(q["cols"])) + "; 99=fehlend")
        elif t == "params":
            for rid, lbl, opts in q["rows"]:
                add(f"{v}_{rid}", nr, title, f'{q["text"]}: {lbl}', "Einfachauswahl",
                    "; ".join(f"{i + 1}={o}" for i, o in enumerate(opts)) + "; 99=fehlend")
        else:
            add(v, nr, title, q["text"], "Freitext", "")
add("zentrum", "", "Abschluss", "Zentrum (freiwillig)", "Freitext", "")
add("email", "", "Abschluss", "E-Mail-Adresse für die Ergebnisse", "Freitext", "")

with open(OUT / "codebuch.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(["Variable", "Frage-Nr.", "Bereich", "Frage / Item", "Typ", "Codierung"])
    w.writerows(code_rows)

with open(OUT / "dateneingabe.csv", "w", newline="", encoding="utf-8-sig") as f:
    csv.writer(f, delimiter=";").writerow(variables)

print(f"{n_items} Fragen, {len(variables)} Variablen")

# Daten für build_docx.js (Word-Version)
import json
(OUT / "fragen.json").write_text(json.dumps([[t, qs] for _, t, qs in SECTIONS], ensure_ascii=False, indent=1), encoding="utf-8")
