# MSC download as XML and JSON — UEP MSC Exchange 1.0

On the **MSC Upload** page the Author uploads the manuscript (.docx). The
organized preview appears as before, and its header now has **Download MSC
⬇ XML · ⬇ JSON**. Both files carry the whole manuscript in one defined schema:

| Format | Schema | Namespace / id |
|---|---|---|
| XML | [`/schemas/uep-msc-1.0.xsd`](../public/schemas/uep-msc-1.0.xsd) (W3C XML Schema 1.0) | `urn:uep:msc-exchange:1.0` |
| JSON | [`/schemas/uep-msc-1.0.schema.json`](../public/schemas/uep-msc-1.0.schema.json) (JSON Schema 2020-12) | `https://unified-editorial-platform.onrender.com/schemas/uep-msc-1.0.schema.json` |

The two formats hold the same content; only the spelling differs (XML uses
kebab-case elements and attributes, JSON uses camelCase properties). The
structure follows the JATS idea of *front / body / back*, so it maps easily to
the JATS XML that production will need later.

## What is captured

| Content | JSON | XML | Notes |
|---|---|---|---|
| Source file | `source` | `<source>` | file name, size, SHA-256, export time, exporting user, Word document properties (title, creator, created, modified …) |
| Front matter | `front` | `<front>` | article type (Article / Communication), title, authors (order + corresponding flag), affiliations, correspondence (name, e-mail), ORCID iDs, keywords, and the title-page paragraphs exactly as written |
| Sections | `body.sections[]` | `<body><section>` | recognised type (abstract, introduction, methods, results, conclusion, acknowledgments, contributions, coi, data, si …), label and heading, then the section's blocks in reading order |
| Text | `paragraph`, `heading`, `list` blocks | `<p>`, `<heading>`, `<list>` | plain `text` plus formatted `content` runs: bold, italic, underline, strike, superscript, subscript, links |
| Images | `figure` block | `<figure>` | label ("Figure 1", "Scheme 2"), caption, alt text, and the **image itself** (base64) with media type, file name, size, SHA-256, width and height in pixels. Figures laid out inside a Word table (image + caption) are recognised as figures |
| Graphs | `graph` block | `<graph>` | native Word charts: chart type (bar, column, line, pie, scatter …), title, axes with titles, every series with its **data points** (category/value or x/y). Graphs pasted as pictures are exported as figures |
| Tables | `table` block | `<table>` | label, caption, row and column counts, every row and cell (header flag, colspan, rowspan, formatted text, any images in cells), table footnotes |
| Equations | `equations[]` + `equation` block / `formula` runs | `<equations>` + `<display-formula>` / `<inline-formula>` | each Word equation once, with plain text, **LaTeX** (renders with KaTeX / MathJax) and the original OMML. Display equations sit in the body; inline equations are referenced from the paragraph they appear in |
| References | `references[]` | `<references>` | order, original label ("(1)", "[1]"), text with formatting, DOI and URL when present |
| Embedded objects | `embeddedObjects[]` | `<embedded-objects>` | OLE objects such as ChemDraw structures (program id, file, size); their preview picture is exported as a figure |
| Quality | `missingSections`, `statistics` | `<missing-sections>`, `<statistics>` | required sections not found; counts of sections, paragraphs, words, figures, tables, graphs, equations, references |

## Example (JSON, shortened)

```json
{
  "$schema": "https://unified-editorial-platform.onrender.com/schemas/uep-msc-1.0.schema.json",
  "schema": { "name": "UEP MSC Exchange", "version": "1.0", "namespace": "urn:uep:msc-exchange:1.0" },
  "source": { "fileName": "sample-msc-graph-JACS.docx", "sizeBytes": 18057, "sha256": "…", "exportedAt": "2026-12-20T…Z", "exportedBy": "Admin" },
  "front": { "articleType": "Article", "title": "Photoinduced Copper-Catalyzed C–N Coupling …",
             "authors": [{ "seq": 1, "name": "Priya R. Nair", "corresponding": false }, …], "keywords": ["copper catalysis", …] },
  "body": { "sections": [
    { "id": "S5", "type": "results", "label": "Results and Discussion", "title": "Results and Discussion", "blocks": [
      { "type": "paragraph", "id": "P9", "text": "Initial experiments …", "content": [{ "text": "Initial experiments …" }] },
      { "type": "table", "id": "T1", "label": "Table 1", "caption": "Optimization of …", "rowCount": 6, "columnCount": 5,
        "rows": [{ "cells": [{ "header": true, "colspan": 1, "rowspan": 1, "text": "Entry", "content": [{ "text": "Entry", "marks": ["bold"] }] }, …] }, …] },
      { "type": "figure", "id": "F1", "label": "Figure 1", "caption": "Isolated yields …",
        "image": { "mediaType": "image/png", "fileName": "figure-1.png", "width": 480, "height": 300, "encoding": "base64", "data": "iVBORw0…" } },
      { "type": "graph", "id": "G1", "label": "Figure 3", "chartType": "column", "title": "Isolated yield versus copper loading",
        "axes": [{ "kind": "cat", "position": "b", "title": "Cu catalyst loading" }, { "kind": "val", "position": "l", "title": "Isolated yield (%)" }],
        "series": [{ "name": "4-Chloroanisole", "chartType": "column", "points": [{ "category": "0.5 mol %", "value": 61 }, …] }, …] }
    ] } ] },
  "references": [{ "id": "R1", "seq": 1, "label": "(1)", "text": "Alvarez, M.; Chen, L. …", "doi": null, "url": null }],
  "equations": [{ "id": "E1", "display": "inline", "text": "k_obs = k_q·I·[Cu]·[ArCl]", "latex": "k\\_obs = k\\_q\\cdot I\\cdot [Cu]\\cdot [ArCl]", "omml": "<m:oMath>…" }],
  "statistics": { "sections": 10, "figures": 2, "tables": 1, "graphs": 1, "equations": 1, "references": 16, … }
}
```

## The same in XML (shortened)

```xml
<msc xmlns="urn:uep:msc-exchange:1.0" schema-version="1.0" xsi:schemaLocation="urn:uep:msc-exchange:1.0 https://…/uep-msc-1.0.xsd">
  <source file-name="sample-msc-graph-JACS.docx" size-bytes="18057" sha256="…" exported-at="…"/>
  <front article-type="Article"><title>Photoinduced Copper-Catalyzed …</title><authors><author seq="1" corresponding="false">Priya R. Nair</author>…</authors>…</front>
  <body>
    <section id="S5" type="results" label="Results and Discussion"><title>Results and Discussion</title>
      <p id="P9">Initial experiments …</p>
      <table id="T1" rows="6" columns="5"><label>Table 1</label><caption>Optimization of …</caption><row><cell header="true"><b>Entry</b></cell>…</row>…</table>
      <figure id="F1"><label>Figure 1</label><caption>Isolated yields …</caption><image media-type="image/png" file-name="figure-1.png" width="480" height="300" encoding="base64" …>iVBORw0…</image></figure>
      <graph id="G1" chart-type="column"><label>Figure 3</label><title>Isolated yield versus copper loading</title>
        <axes><axis kind="cat" position="b">Cu catalyst loading</axis>…</axes>
        <series-list><series name="4-Chloroanisole" chart-type="column"><point category="0.5 mol %" value="61"/>…</series>…</series-list></graph>
    </section>
  </body>
  <references><reference id="R1" seq="1" label="(1)"><text>Alvarez, M.; …</text></reference>…</references>
  <equations><equation id="E1" display="inline"><text>…</text><latex>…</latex><omml><![CDATA[<m:oMath>…]]></omml></equation></equations>
  <embedded-objects/><missing-sections/>
  <statistics sections="10" figures="2" tables="1" graphs="1" equations="1" references="16" …/>
</msc>
```

## API

| Method & path | Role | Purpose |
|---|---|---|
| `POST /api/author/preview`, `POST /api/author/check` | Author | Now also return `exportId` for the uploaded MSC (kept in memory for 1 hour) |
| `GET /api/author/export/:exportId/xml` · `…/json` | Author (owner) | Download the MSC as XML or JSON (attachment `<file>.uep-msc.xml` / `.json`) |
| `POST /api/author/export?format=xml\|json` (multipart `msc`) | Author | One-step: upload a .docx and get the export back |
| `GET /schemas/uep-msc-1.0.xsd`, `GET /schemas/uep-msc-1.0.schema.json` | public | The schemas |

Every download is recorded in the audit trail as `msc.export`.

## Code

* `src/msc-export.js` — reads the .docx (Word XML, charts, equations, embedded objects) and builds the export; `toJson()` / `toXml()` serialise it.
* `public/js/author.js` + `public/author.html` — Download MSC buttons in the *Uploaded MSC* preview header.
* `scripts/make-graph-sample.js` — builds `samples/sample-msc-graph-JACS.docx` (passing JACS sample with a native Word chart).
* `npm test` downloads both formats for the graph sample and checks figures, table, graph data, equation and references, and validates the JSON against the JSON Schema. Validate an XML download with `xmllint --noout --schema public/schemas/uep-msc-1.0.xsd <file>.xml`.

## Limits of the prototype

* Images keep their original format (PNG, JPEG, EMF …); EMF/WMF previews of ChemDraw objects do not display in browsers, but are exported as-is.
* Charts are read from the values Word caches in the .docx; an embedded Excel workbook behind a chart is not exported.
* Equation LaTeX covers fractions, scripts, radicals, n-ary operators, delimiters, accents, matrices and equation arrays; the original OMML is always included for anything else.
* Uploads are kept in server memory for an hour (at most 12), so after a server restart the Author uploads the MSC again to download it.
