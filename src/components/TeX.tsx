import { useMemo } from 'react';
import katex from 'katex';

function renderSegment(text: string): string {
  // Split on $...$ inline maths; everything else is plain text.
  const parts = text.split(/\$([^$]+)\$/g);
  return parts
    .map((part, i) => {
      if (i % 2 === 1) {
        return katex.renderToString(part, { throwOnError: false, output: 'html' });
      }
      return part
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/\n/g, '<br/>');
    })
    .join('');
}

/** Renders text with $...$ inline maths. Multi-line via \n. */
export function TeX({ children, block }: { children: string; block?: boolean }) {
  const html = useMemo(() => renderSegment(children), [children]);
  if (block) return <div className="tex-block" dangerouslySetInnerHTML={{ __html: html }} />;
  return <span dangerouslySetInnerHTML={{ __html: html }} />;
}