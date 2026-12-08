// Erzeugt fragebogen.docx aus fragen.json (wird von generate.py geschrieben).
// Aufruf: python3 generate.py && node build_docx.js
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, BorderStyle, AlignmentType,
  ShadingType, CheckBox, Footer, PageNumber, PositionalTab, PositionalTabAlignment, PositionalTabRelativeTo,
  PositionalTabLeader, TabStopType, VerticalAlign, TableLayoutType,
} = require("docx");

const DIR = __dirname;
const SECTIONS = JSON.parse(fs.readFileSync(path.join(DIR, "fragen.json"), "utf8"));

const FONT = "Arial";
const PAGE_W = 11906, MARGIN = 1134, CONTENT = PAGE_W - 2 * MARGIN; // A4, 2 cm Rand
const IND = 567; // Einzug der Antworten (1 cm)
const NONE = { style: BorderStyle.NONE, size: 0, color: "FFFFFF" };
const NOB = { top: NONE, bottom: NONE, left: NONE, right: NONE, insideHorizontal: NONE, insideVertical: NONE };
const LINE = { style: BorderStyle.SINGLE, size: 4, color: "808080" };
const LINES = { top: LINE, bottom: LINE, left: LINE, right: LINE, insideHorizontal: LINE, insideVertical: LINE };

const box = () => new CheckBox({ checked: false });
const t = (text, o = {}) => new TextRun({ text, font: FONT, ...o });

function optRuns(label, other) {
  const runs = [box(), t(" " + label)];
  if (other) runs.push(t(" ______________"));
  return runs;
}

const cell = (children, width, o = {}) =>
  new TableCell({ children, width: { size: width, type: WidthType.DXA }, margins: { top: 20, bottom: 20, left: 60, right: 60 }, ...o });

function optionTable(q) {
  const opts = q.options.map((o) => [o, false]);
  if (q.other) opts.push(["Andere:", true]);
  const n = Math.max(1, Math.min(q.cols || 3, 4));
  const w = CONTENT - IND, cw = Math.floor(w / n);
  const widths = Array(n).fill(cw); widths[n - 1] += w - cw * n;
  const rows = [];
  for (let i = 0; i < opts.length; i += n) {
    const last = i + n >= opts.length;
    rows.push(new TableRow({
      cantSplit: true,
      children: widths.map((cw2, j) => {
        const o = opts[i + j];
        return cell([new Paragraph({ keepNext: !last, children: o ? optRuns(o[0], o[1]) : [] })], cw2);
      }),
    }));
  }
  return new Table({ rows, columnWidths: widths, width: { size: w, type: WidthType.DXA }, indent: { size: IND, type: WidthType.DXA },
    borders: NOB, layout: TableLayoutType.FIXED });
}

function headRuns(c) {
  const parts = c.replace(/\u00ad/g, "-\n").replace(/(Druck|Volumen)(kontrolliert|unterstützt)/g, "$1-\n$2").replace(/ \(/, "\n(").replace("Volumengarantie", "Volumen-\ngarantie").split("\n");
  return parts.map((p, i) => t(p, { size: 15, break: i ? 1 : 0 }));
}

function gridTable(q) {
  const w = CONTENT - IND, first = q.cols.length > 5 ? 2300 : 2800, rest = w - first, cw = Math.floor(rest / q.cols.length);
  const widths = [first, ...q.cols.map(() => cw)]; widths[widths.length - 1] += rest - cw * q.cols.length;
  const head = new TableRow({ tableHeader: true, cantSplit: true, children: [cell([new Paragraph({ keepNext: true })], first),
    ...q.cols.map((c, i) => cell([new Paragraph({ keepNext: true, alignment: AlignmentType.CENTER, children: headRuns(c) })],
      widths[i + 1], { verticalAlign: VerticalAlign.BOTTOM }))] });
  const body = q.rows.map(([, lbl], ri) => new TableRow({ cantSplit: true, children: [
    cell([new Paragraph({ keepNext: ri < q.rows.length - 1, children: [t(lbl)] })], first),
    ...q.cols.map((_, i) => cell([new Paragraph({ alignment: AlignmentType.CENTER, children: [box()] })], widths[i + 1],
      { verticalAlign: VerticalAlign.CENTER }))] }));
  return new Table({ rows: [head, ...body], columnWidths: widths, width: { size: w, type: WidthType.DXA },
    indent: { size: IND, type: WidthType.DXA }, borders: LINES, layout: TableLayoutType.FIXED });
}

function paramsTable(q) {
  const w = CONTENT - IND, first = 3300, widths = [first, w - first];
  const rows = q.rows.map(([, lbl, opts], ri) => new TableRow({ cantSplit: true, children: [
    cell([new Paragraph({ keepNext: ri < q.rows.length - 1, children: [t(lbl)] })], first),
    cell([new Paragraph({ children: opts.flatMap((o, i) => [...(i ? [t("   ")] : []), box(), t(" " + o.replace(/ /g, " "))]) })], widths[1]),
  ] }));
  return new Table({ rows, columnWidths: widths, width: { size: w, type: WidthType.DXA }, indent: { size: IND, type: WidthType.DXA },
    borders: LINES, layout: TableLayoutType.FIXED });
}

function question(q) {
  const hint = { multi: "Mehrfachnennung möglich", single: "bitte nur eine Antwort" }[q.type] || q.note || "";
  const out = [new Paragraph({
    keepNext: true, keepLines: true, spacing: { before: 140, after: 50 },
    indent: { left: IND, hanging: IND }, tabStops: [{ type: TabStopType.LEFT, position: IND }],
    children: [t(q.nr + "\t" + q.text), ...(hint ? [t(` (${hint})`, { italics: true, size: 17 })] : [])],
  })];
  if (q.type === "single" || q.type === "multi") out.push(optionTable(q));
  else if (q.type === "grid") out.push(gridTable(q));
  else if (q.type === "params") out.push(paramsTable(q));
  else for (let i = 0; i < (q.lines || 2); i++)
    out.push(new Paragraph({ indent: { left: IND }, spacing: { before: 240 }, tabStops: [{ type: TabStopType.RIGHT, position: CONTENT, leader: "underscore" }], children: [t("\t")] }));
  return out;
}

const P = (text, o = {}) => new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { after: 100 }, children: [t(text)], ...o });
const fillLine = (label) => new Paragraph({ spacing: { before: 240 }, tabStops: [{ type: TabStopType.RIGHT, position: CONTENT, leader: "underscore" }],
  children: [t(label + " \t")] });

const children = [
  new Paragraph({ spacing: { after: 280 }, tabStops: [{ type: TabStopType.RIGHT, position: CONTENT }], border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: "000000", space: 2 } },
    children: [t("[Klinik / Abteilung]", { size: 17 }),
      new TextRun({ font: FONT, size: 17, children: ["\t[Ort], im [Monat] 2026"] })] }),
  new Paragraph({ spacing: { after: 60 }, children: [t("Fragebogen: Therapiestandards in der postoperativen kinderkardiologischen Intensivmedizin", { bold: true, size: 27 })] }),
  new Paragraph({ spacing: { after: 240 }, children: [t("Umfrage an den kinderkardiologischen Intensivstationen in Deutschland, Österreich und der Schweiz", { size: 21 })] }),
  P("Sehr geehrte Kolleginnen und Kollegen,"),
  P("mit dieser Umfrage möchten wir erfassen, wie herzoperierte Kinder auf den kinderkardiologischen Intensivstationen im deutschsprachigen Raum postoperativ behandelt werden. Für viele Bereiche, von der Beatmung bis zum Kostaufbau, gibt es kaum verbindliche Empfehlungen, und das Vorgehen unterscheidet sich von Zentrum zu Zentrum. Uns interessiert deshalb, wie es bei Ihnen gehandhabt wird."),
  P("Das Ausfüllen dauert etwa 10 Minuten. Bitte kreuzen Sie jeweils das übliche Vorgehen Ihrer Station an, nicht Ihre persönliche Präferenz, und schicken Sie pro Zentrum nur einen Bogen zurück. Wenn nicht anders angegeben, beziehen sich die Fragen auf einen Patienten nach Herzoperation mit Herz-Lungen-Maschine und unkompliziertem Verlauf."),
  P("Die Auswertung erfolgt anonym. Die Angabe Ihres Zentrums am Ende des Bogens ist freiwillig und dient nur dazu, Doppelantworten zu erkennen. Die Ergebnisse stellen wir Ihnen auf Wunsch gerne zur Verfügung."),
  P("Bitte senden Sie den ausgefüllten Bogen bis zum [Datum] per E-Mail an [E-Mail-Adresse], per Fax an [Faxnummer] oder per Post an [Adresse]. Sie können die Kästchen direkt in Word anklicken oder den ausgedruckten Bogen von Hand ausfüllen."),
  P("Vielen Dank für Ihre Unterstützung!"),
  P("Mit freundlichen kollegialen Grüßen", { spacing: { before: 120, after: 360 } }),
  new Paragraph({ children: [t("[Name]")] }),
  new Paragraph({ spacing: { after: 120 }, children: [t("[Funktion, Klinik]")] }),
];

SECTIONS.forEach(([title, qs], si) => {
  children.push(new Paragraph({ keepNext: true, spacing: { before: 280, after: 40 }, shading: { type: ShadingType.CLEAR, fill: "E4E4E4", color: "auto" },
    children: [t(`${si + 1}  ${title}`, { bold: true })] }));
  qs.forEach((q) => children.push(...question(q)));
});
children.push(fillLine("Zentrum (freiwillig):"), fillLine("E-Mail-Adresse für die Ergebnisse (optional):"),
  new Paragraph({ spacing: { before: 240 }, children: [t("Vielen Dank für Ihre Mitarbeit.")] }));

const doc = new Document({
  creator: "", title: "Fragebogen Therapiestandards",
  styles: { default: { document: { run: { font: FONT, size: 20 }, paragraph: { spacing: { after: 0, line: 252 } } } } },
  sections: [{
    properties: { page: { size: { width: PAGE_W, height: 16838 }, margin: { top: 1020, bottom: 1020, left: MARGIN, right: MARGIN, footer: 500 } } },
    footers: { default: new Footer({ children: [new Paragraph({ tabStops: [{ type: TabStopType.RIGHT, position: CONTENT }], children: [
      t("Umfrage Therapiestandards Kinderkardiologische Intensivmedizin, Version 1.0", { size: 15 }),
      new TextRun({ font: FONT, size: 15, children: ["\tSeite "] }), new TextRun({ font: FONT, size: 15, children: [PageNumber.CURRENT] }),
      t(" von ", { size: 15 }), new TextRun({ font: FONT, size: 15, children: [PageNumber.TOTAL_PAGES] })] })] }) },
    children,
  }],
});

Packer.toBuffer(doc).then((b) => {
  const out = path.join(DIR, "fragebogen.docx");
  fs.writeFileSync(out, b);
  // Kästchen so ablegen, wie Word es selbst tut (Textzeichen statt w:sym), damit sie überall leer dargestellt werden
  require("child_process").execFileSync("python3", ["-c", `
import sys, zipfile, shutil
src = sys.argv[1]; tmp = src + ".tmp"
zin = zipfile.ZipFile(src)
with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
    for it in zin.infolist():
        if it.filename.endswith("/"): continue
        d = zin.read(it.filename)
        if it.filename == "word/document.xml":
            d = d.decode().replace('<w:r><w:sym w:char="2610" w:font="MS Gothic"/></w:r>',
                '<w:r><w:rPr><w:rFonts w:ascii="MS Gothic" w:eastAsia="MS Gothic" w:hAnsi="MS Gothic" w:hint="eastAsia"/></w:rPr><w:t>\u2610</w:t></w:r>').encode()
        zout.writestr(it, d)
shutil.move(tmp, src)
`, out]);
  console.log("fragebogen.docx geschrieben");
});
