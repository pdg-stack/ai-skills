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
 *     "marginsIn": 0.5,
 *     "nameSizePt": 18,
 *     "headingSizePt": 11,
 *     "entryHeaderSizePt": 10.5,
 *     "bodySizePt": 10.5,
 *     "headerAlign": "center",     // "center" | "left"
 *     "strictOnePage": true        // if false, no page-break enforcement; review doc notes candidate needs to trim
 *   },
 *   "abbreviations": true,         // enable automatic abbreviation of common terms (default: true)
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
      marginsIn: 0.5,
      nameSizePt: 18,
      headingSizePt: 11,
      entryHeaderSizePt: 10.5,
      bodySizePt: 10.5,
      headerAlign: "center", // "center" | "left"
      strictOnePage: true, // if false, no page-break enforcement; review doc to note candidate needs to trim
    },
    userStyle
  );
}

// Abbreviation map: common terms that should be shortened for space efficiency
const abbreviationMap = {
  " Senior ": " Sr. ",
  "Senior ": "Sr. ",
  " Director ": " Dir. ",
  "Director ": "Dir. ",
  " Manager ": " Mgr. ",
  "Manager ": "Mgr. ",
  " Associate ": " Assoc. ",
  "Associate ": "Assoc. ",
  "Chief Operating Officer": "COO",
  "Chief Financial Officer": "CFO",
  "Chief Executive Officer": "CEO",
  "Chief Technology Officer": "CTO",
  "Vice President": "VP",
  "Master of Business Administration": "MBA",
  "Bachelor of Commerce": "B.Com",
  "Bachelor of Science": "B.Sc.",
  "Bachelor of Engineering": "B.E.",
  "Bachelor of Arts": "B.A.",
  "Bachelor of Technology": "B.Tech.",
  "Post-Graduate Diploma": "PGD",
  "January ": "Jan ",
  "February ": "Feb ",
  "March ": "Mar ",
  "April ": "Apr ",
  "May ": "May ",
  "June ": "Jun ",
  "July ": "Jul ",
  "August ": "Aug ",
  "September ": "Sep ",
  "October ": "Oct ",
  "November ": "Nov ",
  "December ": "Dec ",
  // Year abbreviations: 2023 -> '23, 2015 -> '15, etc.
  "2025": "'25",
  "2024": "'24",
  "2023": "'23",
  "2022": "'22",
  "2021": "'21",
  "2020": "'20",
  "2019": "'19",
  "2018": "'18",
  "2017": "'17",
  "2016": "'16",
  "2015": "'15",
  "2014": "'14",
  "2013": "'13",
  "2012": "'12",
  "2011": "'11",
  "2010": "'10",
  "2009": "'09",
  "2008": "'08",
  "2007": "'07",
  "2006": "'06",
  "2005": "'05",
  "2004": "'04",
  "2003": "'03",
  "2002": "'02",
  "2001": "'01",
  "2000": "'00",
};

// Apply abbreviations to text (opt-in via style.abbreviations flag)
function applyAbbreviations(text, enabled = true) {
  if (!enabled) return text;
  let result = text;
  for (const [full, abbr] of Object.entries(abbreviationMap)) {
    result = result.replace(new RegExp(full, "g"), abbr);
  }
  return result;
}

// Restructure professional experience entry: merge designation into the header line.
// Company stays bold, designation renders italic, separated by " – " (em-dash).
// Instead of merging into a single string, we mark the entry with a flag so the
// renderer can produce two TextRuns: bold company + italic designation.
function restructureProfessionalEntry(entry) {
  if (!entry || !entry.subtitle) return entry;
  
  return {
    ...entry,
    _inlineDesignation: entry.subtitle, // signals the renderer to add italic designation
    subtitle: null, // remove subtitle line (no longer a separate paragraph)
  };
}

// Restructure education entry for inline format:
//   **Institution**, Degree [GPA X.X/4.0]                    'YY – 'YY
// Institution is bold (stays in entry.left), degree+GPA rendered as non-bold via
// _inlineDegreeLine. Tenure extracted as a year range for right-aligned display.
function restructureEducationEntry(entry) {
  if (!entry || !entry.subtitle) return entry;
  
  // Extract year range or single year from right field. An optional month token
  // (e.g. "Jun", "Jun.", "June") is allowed on either side so month+year formats
  // like "Jun '12 – Mar '14" parse correctly, not just plain years like "2012 - 2014".
  let tenure = "";
  if (entry.right) {
    const monthTok = "(?:[A-Za-z]{3,9}\\.?\\s*)?";
    const rangeMatch = entry.right.match(
      new RegExp(`(${monthTok}'?\\d{2,4}\\s*[-–]\\s*${monthTok}'?\\d{2,4})`)
    );
    const singleMatch = entry.right.match(new RegExp(`(${monthTok}'?\\d{2,4})\\s*$`));
    if (rangeMatch) {
      tenure = rangeMatch[1];
    } else if (singleMatch) {
      tenure = singleMatch[1];
    }
  }
  
  // Parse subtitle to separate degree from GPA, wrap GPA in []
  let degreeLine = entry.subtitle;
  // If subtitle contains GPA info like "GPA 3.7/4.0" or "GPA: 3.7", wrap in []
  degreeLine = degreeLine.replace(/;\s*GPA\s*:?\s*([^\]]+?)$/i, " [GPA $1]");
  degreeLine = degreeLine.replace(/,\s*GPA\s*:?\s*([^\]]+?)$/i, " [GPA $1]");
  
  return {
    ...entry,
    // left stays as institution name (bold)
    _inlineDegreeLine: degreeLine, // non-bold degree+GPA, rendered after institution
    right: tenure || "[MMM'YY – MMM'YY]", // placeholder if no tenure found
    subtitle: null,
  };
}

// Restructure extracurricular entries: show only activity name and role/description, no city/tenure
function restructureExtracurricularEntry(entry) {
  if (!entry || !entry.left) return entry;
  
  // Keep only the activity name (left), drop city/country/tenure from right field
  return {
    ...entry,
    right: "", // remove city and tenure display
  };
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

// Renders inline runs with **bold** support; accepts optional bullet character to render
// before the text with the same size as body text
function renderInlineRuns(text, baseRunOptions, smallBullet = false) {
  const parts = String(text ?? "").split(/\*\*(.+?)\*\*/g);
  const runs = parts
    .filter((part) => part.length > 0)
    .map(
      (part, i) => {
        const isBold = i % 2 === 1;
        // Check if this part is a URL (starts with http/https or looks like linkedin.com/...)
        const urlMatch = part.match(/(https?:\/\/[^\s]+|linkedin\.com\/[^\s]+)/);
        if (urlMatch && !isBold) {
          const url = urlMatch[1];
          const beforeUrl = part.substring(0, urlMatch.index);
          const afterUrl = part.substring(urlMatch.index + url.length);
          const runs = [];
          if (beforeUrl) {
            runs.push(
              new TextRun({
                ...baseRunOptions,
                text: beforeUrl,
                bold: false,
              })
            );
          }
          // Add hyperlink text run
          runs.push(
            new TextRun({
              ...baseRunOptions,
              text: url,
              bold: false,
              color: "0563C1", // standard hyperlink blue
              underline: { type: "single" },
              link: url.startsWith("http") ? url : `https://${url}`,
            })
          );
          if (afterUrl) {
            runs.push(
              new TextRun({
                ...baseRunOptions,
                text: afterUrl,
                bold: false,
              })
            );
          }
          return runs;
        }
        return [
          new TextRun({
            ...baseRunOptions,
            text: part,
            bold: isBold ? true : baseRunOptions.bold || false,
          }),
        ];
      }
    )
    .flat();
  
  // If smallBullet is true, prepend a bullet character at the SAME font and size as body text
  if (smallBullet && baseRunOptions.size) {
    runs.unshift(
      new TextRun({
        text: "• ",
        size: baseRunOptions.size,
        font: baseRunOptions.font, // must match body font exactly — no fallback
      })
    );
  }
  
  return runs;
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
    // Parse contact line for LinkedIn URLs and make them hyperlinks
    const contactParts = data.contact.split("|").map((part) => part.trim());
    const contactRuns = [];
    
    contactParts.forEach((part, idx) => {
      if (idx > 0) {
        // Add separator between parts
        contactRuns.push(
          new TextRun({
            text: " | ",
            size: halfPt(style.bodySizePt),
            font: style.font,
          })
        );
      }
      
      // Check if this part is a LinkedIn URL
      const linkedinMatch = part.match(/(linkedin\.com\/in\/[^\s]+|https?:\/\/(www\.)?linkedin\.com\/in\/[^\s]+)/i);
      if (linkedinMatch) {
        const url = linkedinMatch[1];
        const fullUrl = url.startsWith("http") ? url : `https://${url}`;
        contactRuns.push(
          new TextRun({
            text: part,
            color: "0563C1", // hyperlink blue
            underline: { type: "single" },
            size: halfPt(style.bodySizePt),
            font: style.font,
            link: fullUrl,
          })
        );
      } else {
        // Regular contact info (email, phone, etc.)
        contactRuns.push(
          new TextRun({
            text: part,
            size: halfPt(style.bodySizePt),
            font: style.font,
          })
        );
      }
    });
    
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
        children: contactRuns,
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

    // Check section type for layout restructuring
    const isEducationSection = (section.heading || "").toUpperCase().includes("EDUCATION");
    const isExtracurricularSection = (section.heading || "").toUpperCase().includes("EXTRACURRICULAR");
    const isProfessionalSection = (section.heading || "").toUpperCase().includes("EXPERIENCE") ||
                                  (section.heading || "").toUpperCase().includes("PROFESSIONAL");

    (section.entries || []).forEach((entry) => {
      // Professional Experience: merge subtitle (designation) into header line
      if (isProfessionalSection && entry.subtitle && !isEducationSection) {
        entry = restructureProfessionalEntry(entry);
      }
      // Restructure education entries for inline format (institution + degree + GPA + tenure on one line)
      if (isEducationSection && entry.subtitle) {
        entry = restructureEducationEntry(entry);
      }
      // Restructure extracurricular entries to remove city and tenure
      if (isExtracurricularSection && entry.right) {
        entry = restructureExtracurricularEntry(entry);
      }
      if (entry.label !== undefined) {
        // "line" entry, e.g. Skills section rows: "Skills: SQL, Python, ..."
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
              ...renderInlineRuns(applyAbbreviations(entry.text || "", data.abbreviations !== false), {
                size: halfPt(style.bodySizePt),
                font: style.font,
              }),
            ],
          })
        );
        return;
      }

      // "role" entry: header line. For Professional Experience entries with
      // _inlineDesignation, the header renders as:
      //   **Company** – *Designation*                     Location | Tenure
      // Company is bold, designation is italic, separated by " – ".
      // For other entries (Education, etc.) the left field is rendered bold as before.
      
      // Calculate total left-side width including inline designation or degree line
      const leftText = applyAbbreviations(entry.left || "", data.abbreviations !== false);
      const desigText = entry._inlineDesignation
        ? applyAbbreviations(entry._inlineDesignation, data.abbreviations !== false)
        : "";
      const degreeText = entry._inlineDegreeLine
        ? applyAbbreviations(entry._inlineDegreeLine, data.abbreviations !== false)
        : "";
      
      // Build the full left string for width estimation
      let fullLeftText = leftText;
      if (desigText) fullLeftText += ` – ${desigText}`;
      if (degreeText) fullLeftText += `, ${degreeText}`;
      
      const leftW = approxTextWidthPt(fullLeftText, style.entryHeaderSizePt, {
        bold: true, // over-estimate to be safe
      });
      const rightW = entry.right
        ? approxTextWidthPt(
            applyAbbreviations(entry.right, data.abbreviations !== false),
            style.entryHeaderSizePt
          )
        : 0;
      const minGapPt = 8;
      const fitsOneLine =
        !entry.right || leftW + rightW + minGapPt <= usableWidthPt;

      // Build the left-side runs:
      // Professional Experience: **Company** – *Designation*
      // Education: **Institution**, Degree [GPA X.X/4.0]
      const buildLeftRuns = () => {
        const runs = [
          new TextRun({
            text: leftText,
            bold: true,
            size: halfPt(style.entryHeaderSizePt),
            font: style.font,
          }),
        ];
        // Professional Experience: italic designation after dash
        if (desigText) {
          runs.push(
            new TextRun({
              text: " – ",
              size: halfPt(style.entryHeaderSizePt),
              font: style.font,
            })
          );
          runs.push(
            new TextRun({
              text: desigText,
              italics: true,
              size: halfPt(style.entryHeaderSizePt),
              font: style.font,
            })
          );
        }
        // Education: non-bold degree line after comma
        if (degreeText) {
          runs.push(
            new TextRun({
              text: ", ",
              size: halfPt(style.entryHeaderSizePt),
              font: style.font,
            })
          );
          runs.push(
            new TextRun({
              text: degreeText,
              size: halfPt(style.entryHeaderSizePt),
              font: style.font,
            })
          );
        }
        return runs;
      };

      if (fitsOneLine) {
        const headerRuns = buildLeftRuns();
        if (entry.right) {
          headerRuns.push(
            new TextRun({ children: [new Tab()] })
          );
          headerRuns.push(
            new TextRun({
              text: applyAbbreviations(entry.right, data.abbreviations !== false),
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
            children: buildLeftRuns(),
          })
        );
        if (entry.right) {
          children.push(
            new Paragraph({
              alignment: AlignmentType.RIGHT,
              spacing: { after: twentiethsOfPt(0) },
              children: [
                new TextRun({
                  text: applyAbbreviations(entry.right, data.abbreviations !== false),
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
            children: renderInlineRuns(applyAbbreviations(entry.subtitle, data.abbreviations !== false), {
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
            indent: { left: 0, hanging: 0 }, // no indentation; bullet rendered inline
            spacing: { after: twentiethsOfPt(2) },
            children: renderInlineRuns(applyAbbreviations(bulletText, data.abbreviations !== false), {
              size: halfPt(style.bodySizePt),
              font: style.font,
            }, true), // true = render small bullet character inline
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