'use strict';
/**
 * Builds samples/sample-msc-graph-JACS.docx: the passing JACS sample with a
 * native (editable) Word chart added as Figure 3, so the MSC XML / JSON
 * export can be shown with a graph's type, axes, series and data points.
 * Usage: node scripts/make-graph-sample.js
 */
const fs = require('fs');
const path = require('path');
const JSZip = require('jszip');

const SRC = path.join(__dirname, '..', 'samples', 'sample-msc-pass-JACS.docx');
const OUT = path.join(__dirname, '..', 'samples', 'sample-msc-graph-JACS.docx');

const C = 'http://schemas.openxmlformats.org/drawingml/2006/chart';
const A = 'http://schemas.openxmlformats.org/drawingml/2006/main';
const R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships';

const categories = ['0.5 mol %', '1 mol %', '2 mol %', '5 mol %'];
const series = [
  { name: '4-Chloroanisole', values: [61, 78, 89, 94] },
  { name: '4-Chlorobenzonitrile', values: [70, 85, 93, 96] }
];

const strCache = (vals) => `<c:strCache><c:ptCount val="${vals.length}"/>${vals.map((v, i) => `<c:pt idx="${i}"><c:v>${v}</c:v></c:pt>`).join('')}</c:strCache>`;
const numCache = (vals) => `<c:numCache><c:formatCode>General</c:formatCode><c:ptCount val="${vals.length}"/>${vals.map((v, i) => `<c:pt idx="${i}"><c:v>${v}</c:v></c:pt>`).join('')}</c:numCache>`;
const title = (t) => `<c:title><c:tx><c:rich><a:bodyPr/><a:p><a:r><a:t>${t}</a:t></a:r></a:p></c:rich></c:tx><c:overlay val="0"/></c:title>`;

const chartXml = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<c:chartSpace xmlns:c="${C}" xmlns:a="${A}" xmlns:r="${R}"><c:chart>${title('Isolated yield versus copper loading')}<c:autoTitleDeleted val="0"/><c:plotArea><c:layout/>
<c:barChart><c:barDir val="col"/><c:grouping val="clustered"/><c:varyColors val="0"/>
${series.map((s, i) => `<c:ser><c:idx val="${i}"/><c:order val="${i}"/><c:tx><c:strRef><c:f>Sheet1!$${'BC'[i]}$1</c:f>${strCache([s.name])}</c:strRef></c:tx>
<c:cat><c:strRef><c:f>Sheet1!$A$2:$A$5</c:f>${strCache(categories)}</c:strRef></c:cat>
<c:val><c:numRef><c:f>Sheet1!$${'BC'[i]}$2:$${'BC'[i]}$5</c:f>${numCache(s.values)}</c:numRef></c:val></c:ser>`).join('\n')}
<c:gapWidth val="150"/><c:axId val="1001"/><c:axId val="1002"/></c:barChart>
<c:catAx><c:axId val="1001"/><c:scaling><c:orientation val="minMax"/></c:scaling><c:delete val="0"/><c:axPos val="b"/>${title('Cu catalyst loading')}<c:crossAx val="1002"/></c:catAx>
<c:valAx><c:axId val="1002"/><c:scaling><c:orientation val="minMax"/><c:max val="100"/><c:min val="0"/></c:scaling><c:delete val="0"/><c:axPos val="l"/>${title('Isolated yield (%)')}<c:numFmt formatCode="General" sourceLinked="1"/><c:crossAx val="1001"/></c:valAx>
</c:plotArea><c:legend><c:legendPos val="b"/><c:overlay val="0"/></c:legend><c:plotVisOnly val="1"/></c:chart></c:chartSpace>`;

const drawing = `<w:p><w:pPr><w:jc w:val="center"/></w:pPr><w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="5486400" cy="3200400"/><wp:docPr id="900" name="Chart 1"/><a:graphic xmlns:a="${A}"><a:graphicData uri="${C}"><c:chart xmlns:c="${C}" xmlns:r="${R}" r:id="rIdUepChart1"/></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>`;
const caption = `<w:p><w:r><w:rPr><w:b/></w:rPr><w:t xml:space="preserve">Figure 3. </w:t></w:r><w:r><w:t>Effect of copper loading on the isolated yield for two representative aryl chlorides (native Word chart).</w:t></w:r></w:p>`;

(async () => {
  const zip = await JSZip.loadAsync(fs.readFileSync(SRC));
  let doc = await zip.file('word/document.xml').async('string');
  // place the chart right after the Figure 2 caption paragraph
  const at = doc.indexOf('Figure 2.');
  if (at < 0) throw new Error('Figure 2 caption not found in the sample');
  const end = doc.indexOf('</w:p>', at) + '</w:p>'.length;
  doc = doc.slice(0, end) + drawing + caption + doc.slice(end);
  zip.file('word/document.xml', doc);
  zip.file('word/charts/chart1.xml', chartXml);
  let rels = await zip.file('word/_rels/document.xml.rels').async('string');
  rels = rels.replace('</Relationships>', `<Relationship Id="rIdUepChart1" Type="${R}/chart" Target="charts/chart1.xml"/></Relationships>`);
  zip.file('word/_rels/document.xml.rels', rels);
  let ct = await zip.file('[Content_Types].xml').async('string');
  ct = ct.replace('</Types>', '<Override PartName="/word/charts/chart1.xml" ContentType="application/vnd.openxmlformats-officedocument.drawingml.chart+xml"/></Types>');
  zip.file('[Content_Types].xml', ct);
  fs.writeFileSync(OUT, await zip.generateAsync({ type: 'nodebuffer', compression: 'DEFLATE' }));
  console.log(`Wrote ${path.relative(process.cwd(), OUT)}`);
})().catch(e => { console.error(e); process.exit(1); });
