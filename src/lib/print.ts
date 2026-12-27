import katex from 'katex';
import type { Problem } from './types';

function tex(text: string): string {
  return text
    .split(/\$([^$]+)\$/g)
    .map((part, i) =>
      i % 2 === 1
        ? katex.renderToString(part, { throwOnError: false })
        : part.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/\n/g, '<br/>')
    )
    .join('');
}

const PRINT_STYLE = `
#print-root { display: none; }
@media print {
  body * { visibility: hidden; }
  #print-root, #print-root * { visibility: visible; }
  #print-root { display: block; position: absolute; left: 0; top: 0; width: 100%; }
  @page { size: A4; margin: 18mm; }
  #print-root { font-family: Georgia, 'Times New Roman', serif; color: #000; line-height: 1.5; font-size: 12pt; }
  #print-root h1 { font-size: 16pt; } #print-root h3 { font-size: 12.5pt; margin: 14pt 0 4pt; }
  #print-root .meta { color: #333; font-size: 10pt; margin-bottom: 10pt; }
  #print-root .prob { break-inside: avoid; margin-bottom: 12pt; }
  #print-root .q { margin: 6pt 0; } #print-root .qn { font-weight: bold; }
  #print-root .space { height: 60pt; border-bottom: 1px dotted #999; margin: 4pt 0 8pt; }
  #print-root .given { border-collapse: collapse; margin: 4pt 0; font-size: 11pt; }
  #print-root .given td { border: 1px solid #666; padding: 2pt 8pt; }
  #print-root .diff { color: #555; font-size: 9pt; font-weight: normal; }
  #print-root .solutions { break-before: page; }
  #print-root .sol { margin: 6pt 0; font-size: 11pt; }
}
`;

/** Render a clean A4 question paper (with working space) plus a separate
 *  solution paper into a print-only container and open the print / PDF dialog.
 *  Uses the app's already-loaded KaTeX fonts, so it works fully offline. */
export function printPaper(problems: Problem[], title: string) {
  if (!document.getElementById('print-style')) {
    const style = document.createElement('style');
    style.id = 'print-style';
    style.textContent = PRINT_STYLE;
    document.head.appendChild(style);
  }
  document.getElementById('print-root')?.remove();

  const questions = problems
    .map((p, idx) => {
      const levels = p.levels
        .map((lv, j) => `<div class="q"><span class="qn">${idx + 1}.${j + 1}</span> ${tex(lv.question)}<div class="space"></div></div>`)
        .join('');
      const given = p.given
        ? `<table class="given">${p.given.map((g) => `<tr><td>${tex(g.label)}</td><td>${g.value}</td></tr>`).join('')}</table>`
        : '';
      return `<div class="prob"><h3>${idx + 1}. ${tex(p.title)} <span class="diff">[${p.difficulty}]</span></h3><p>${tex(p.statement)}</p>${given}${levels}</div>`;
    })
    .join('');

  const solutions = problems
    .map((p, idx) => {
      const levels = p.levels
        .map((lv, j) => `<div class="sol"><b>${idx + 1}.${j + 1}</b> <i>Answer: ${tex(lv.answer.display)}</i><br/>${tex(lv.solution)}</div>`)
        .join('');
      return `<div class="prob"><h3>${idx + 1}. ${tex(p.title)}</h3>${levels}</div>`;
    })
    .join('');

  const root = document.createElement('div');
  root.id = 'print-root';
  root.innerHTML = `<h1>${title}</h1><div class="meta">Name: ______________________ &nbsp; Date: ____________ &nbsp; Show all working.</div>${questions}<div class="solutions"><h1>Solutions</h1>${solutions}</div>`;
  document.body.appendChild(root);

  const cleanup = () => {
    root.remove();
    window.removeEventListener('afterprint', cleanup);
  };
  window.addEventListener('afterprint', cleanup);
  window.print();
}