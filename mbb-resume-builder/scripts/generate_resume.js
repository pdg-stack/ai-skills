#!/usr/bin/env node
/**
 * generate_resume.js
 *
 * Renders a JSON resume-data file into an MBB-style (McKinsey/BCG/Bain) one-page .docx.
 * See references/formatting-guide.md in this skill for the design rationale behind every
 * default below. Defaults can be overridden per-resume via the "style" block in the data file.
 *
 * Usage:
 *   node generate_resume.js <data.json> <output.docx>
 *
 * Data file schema (see scripts/sample-data.json for a full working example):
 * {
 *   "name": "JANE DOE",
 *   "contact": "New York, NY  |  jane.doe@email.com  |  +1 (555) 123-4567  |  linkedin.com/in/janedoe",
 *   "style": {                     // all optional, shown with defaults
 *     "font": "Times New Roman",   // always ask the candidate first — see formatting-guide.md
 *     "paperSize": "letter",       // "letter" | "a4"
 *     "marginsIn": 0.6,
 *     "nameSizePt": 18,
 *     "headingSizePt": 11,
 *     "entryHeaderSizePt": 10.5,
 *     "bodySizePt": 10.5,
 *     "headerAlign": "center"      // "center" | "left"
 *   },
 *   "sections": [
 *     {
 *       "heading": "PROFESSIONAL EXPERIENCE",
 *       "entries": [
 *         {
 *           "left": "McKinsey & Company",        // bold, left side of the entry header line
 *           "right": "New York, NY | Jul 2023 – Present",  // right-aligned on the same line
 *           "subtitle": "Business Analyst, Corporate Finance Practice",  // optional italic line
 *           "bullets": ["Led ...", "Developed ..."]
 *         }
 *       ]
 *     },
 *     {
 *       "heading": "ADDITIONAL INFORMATION",
 *       "entries": [
 *         { "label": "Skills", "text": "SQL, Python, Tableau, Advanced Excel modeling" },
 *         { "label": "Languages", "text": "English (native), Hindi (fluent), French (professional)" },
 *         { "label": "Interests", "text": "Competitive chess (state-ranked); completed 2 marathons" }
 *       ]
 *     }
 *   ]
 * }
 *
 * Two entry shapes are supported per section:
 *   - "role" entries  -> have "left"/"right"/"bullets" (Professional Experience, Education,
 *                        Extracurricular Activities & Leadership)
 *   - "line" entries   -> have "label"/"text" (Additional Information)
 *
 * Optional inline bold: wrap any span of a bullet, subtitle, or "line" entry's text in
 * **double asterisks** to render it bold — e.g. "Grew GMV **5x to $28M annually**". This is a
 * deliberate authoring choice, not something applied automatically; see
 * references/formatting-guide.md ("Bold usage within the document") for when it's worth using
 * and the consistency rule that comes with it. Leave bullets as plain text if in doubt.
 */

const fs = require("fs");
const path = require("path");
const {
  Document,
  Packer,
  Paragraph,
  TextRun,
  Tab,
  TabStopType,
  AlignmentType,
  BorderStyle,
  PageOrientation,
} = require("docx");

// ---------- unit helpers ----------
const halfPt = (pt) => Math.round(pt * 2); // docx "size" is in half-points
const twentiethsOfPt = (pt) => Math.round(pt * 20); // docx paragraph spacing units
const inchesToDxa = (inches) => Math.round(inches * 1440);

const PAPER_SIZES = {
  letter: { width: 12240, height: 15840 }, // 8.5in x 11in in DXA
  a4: { width: 11906, height: 16838 },
};

function loadStyle(userStyle = {}) {
  return Object.assign(
    {
      font: "Times New Roman",
      paperSize: "letter",
      marginsIn: 0.6,
      nameSizePt: 18,
      headingSizePt: 11,
      entryHeaderSizePt: 10.5,
      bodySizePt: 10.5,
      headerAlign: "center", // "center" | "left"
    },
    userStyle
  );
}

// Crude average-character-width heuristic for proportional business fonts (Calibri, Arial,
// Times New Roman, Garamond all fall in a similar range for mixed-case text). This is not a
// real font metrics engine — it exists only to decide, safely, whether a "left ... right"
// header line risks the two sides colliding, so we can fall back to two lines instead of
// letting a long institution/company name overlap the right-aligned date. When in doubt this
// heuristic over-estimates width, which just means it wraps a little earlier than strictly
// necessary — always the safer failure direction for a one-page resume.
function approxTextWidthPt(text, fontSizePt, { bold = false } = {}) {
  const factor = bold ? 0.56 : 0.5;
  return (text || "").length * fontSizePt * factor;
}

// Splits text on **bold** markers and returns an array of TextRun, so a bullet like
// "Grew GMV **5x to $28M annually**" renders with everything inside the double-asterisks in
// bold and the rest regular. This is an OPTIONAL authoring convenience — see
// references/formatting-guide.md, "Bold usage within the document," for when (and how
// sparingly) to actually use it. Plain text with no ** markers renders exactly as before.
function renderInlineRuns(text, baseRunOptions) {
  const parts = String(text ?? "").split(/\*\*(.+?)\*\*/g);
  // String.split with a capturing group alternates [plain, bold, plain, bold, ...]
  return parts
    .filter((part) => part.length > 0)
    .map(
      (part, i) =>
        new TextRun({
          ...baseRunOptions,
          text: part,
          bold: i % 2 === 1 ? true : baseRunOptions.bold || false,
        })
    );
}

function buildDocDefinition(data) {
  const style = loadStyle(data.style);
  const paper = PAPER_SIZES[style.paperSize] || PAPER_SIZES.letter;
  const margin = inchesToDxa(style.marginsIn);
  const usableWidthTwips = paper.width - margin * 2;
  const usableWidthPt = usableWidthTwips / 20;

  const children = [];

  // ---- Header: name + contact line ----
  const headerAlign =
    style.headerAlign === "left" ? AlignmentType.LEFT : AlignmentType.CENTER;

  children.push(
    new Paragraph({
      alignment: headerAlign,
      spacing: { after: twentiethsOfPt(2) },
      children: [
        new TextRun({
          text: data.name || "",
          bold: true,
          size: halfPt(style.nameSizePt),
          font: style.font,
        }),
      ],
    })
  );

  if (data.contact) {
    children.push(
      new Paragraph({
        alignment: headerAlign,
        border: {
          bottom: {
            color: "808080",
            space: 4,
            style: BorderStyle.SINGLE,
            size: 4,
          },
        },
        spacing: { after: twentiethsOfPt(10) },
        children: [
          new TextRun({
            text: data.contact,
            size: halfPt(style.bodySizePt),
            font: style.font,
          }),
        ],
      })
    );
  }

  // ---- Sections ----
  (data.sections || []).forEach((section) => {
    // Section heading with a bottom rule
    children.push(
      new Paragraph({
        spacing: { before: twentiethsOfPt(8), after: twentiethsOfPt(3) },
        border: {
          bottom: {
            color: "000000",
            space: 1,
            style: BorderStyle.SINGLE,
            size: 6,
          },
        },
        children: [
          new TextRun({
            text: (section.heading || "").toUpperCase(),
            bold: true,
            size: halfPt(style.headingSizePt),
            font: style.font,
          }),
        ],
      })
    );

    (section.entries || []).forEach((entry) => {
      if (entry.label !== undefined) {
        // "line" entry, e.g. Additional Information rows: "Skills: SQL, Python, ..."
        children.push(
          new Paragraph({
            spacing: { after: twentiethsOfPt(2) },
            children: [
              new TextRun({
                text: `${entry.label}: `,
                bold: true,
                size: halfPt(style.bodySizePt),
                font: style.font,
              }),
              ...renderInlineRuns(entry.text || "", {
                size: halfPt(style.bodySizePt),
                font: style.font,
              }),
            ],
          })
        );
        return;
      }

      // "role" entry: header line (left bold, right-aligned via PositionalTab), optional
      // subtitle, then bullets. If the left + right text is long enough that it would
      // collide on one line at this font size, fall back to two lines (left, then right
      // right-aligned below it) rather than letting the two overlap.
      const leftW = approxTextWidthPt(entry.left, style.entryHeaderSizePt, {
        bold: true,
      });
      const rightW = entry.right
        ? approxTextWidthPt(entry.right, style.entryHeaderSizePt)
        : 0;
      const minGapPt = 8;
      const fitsOneLine =
        !entry.right || leftW + rightW + minGapPt <= usableWidthPt;

      if (fitsOneLine) {
        const headerRuns = [
          new TextRun({
            text: entry.left || "",
            bold: true,
            size: halfPt(style.entryHeaderSizePt),
            font: style.font,
          }),
        ];
        if (entry.right) {
          // A standard right tab stop (w:tabs / w:tab), not the newer Word-only
          // PositionalTab (w:ptab) — LibreOffice renders w:ptab inconsistently (it silently
          // collapses to zero width on some lines), which produced real collisions between
          // the left and right text during testing. A classic right-aligned tab stop at the
          // page's usable width is supported consistently across Word, LibreOffice, and
          // Google Docs.
          headerRuns.push(
            new TextRun({ children: [new Tab()] })
          );
          headerRuns.push(
            new TextRun({
              text: entry.right,
              size: halfPt(style.entryHeaderSizePt),
              font: style.font,
            })
          );
        }
        children.push(
          new Paragraph({
            tabStops: [
              { type: TabStopType.RIGHT, position: usableWidthTwips },
            ],
            spacing: { before: twentiethsOfPt(4), after: twentiethsOfPt(0) },
            children: headerRuns,
          })
        );
      } else {
        children.push(
          new Paragraph({
            spacing: { before: twentiethsOfPt(4), after: twentiethsOfPt(0) },
            children: [
              new TextRun({
                text: entry.left || "",
                bold: true,
                size: halfPt(style.entryHeaderSizePt),
                font: style.font,
              }),
            ],
          })
        );
        if (entry.right) {
          children.push(
            new Paragraph({
              alignment: AlignmentType.RIGHT,
              spacing: { after: twentiethsOfPt(0) },
              children: [
                new TextRun({
                  text: entry.right,
                  size: halfPt(style.entryHeaderSizePt),
                  font: style.font,
                }),
              ],
            })
          );
        }
      }

      if (entry.subtitle) {
        children.push(
          new Paragraph({
            spacing: { after: twentiethsOfPt(2) },
            children: renderInlineRuns(entry.subtitle, {
              italics: true,
              size: halfPt(style.bodySizePt),
              font: style.font,
            }),
          })
        );
      }

      (entry.bullets || []).forEach((bulletText) => {
        children.push(
          new Paragraph({
            bullet: { level: 0 },
            spacing: { after: twentiethsOfPt(2) },
            children: renderInlineRuns(bulletText, {
              size: halfPt(style.bodySizePt),
              font: style.font,
            }),
          })
        );
      });
    });
  });

  return new Document({
    sections: [
      {
        properties: {
          page: {
            size: {
              width: paper.width,
              height: paper.height,
              orientation: PageOrientation.PORTRAIT,
            },
            margin: {
              top: margin,
              bottom: margin,
              left: margin,
              right: margin,
            },
          },
        },
        children,
      },
    ],
    styles: {
      default: {
        document: {
          run: { font: style.font, size: halfPt(style.bodySizePt) },
        },
      },
    },
  });
}

async function main() {
  const [, , dataPath, outPath] = process.argv;
  if (!dataPath || !outPath) {
    console.error(
      "Usage: node generate_resume.js <data.json> <output.docx>"
    );
    process.exit(1);
  }
  const data = JSON.parse(fs.readFileSync(path.resolve(dataPath), "utf8"));
  const doc = buildDocDefinition(data);
  const buffer = await Packer.toBuffer(doc);
  fs.writeFileSync(path.resolve(outPath), buffer);
  console.log(`Wrote ${outPath}`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
