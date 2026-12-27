import { useState } from 'react';
import formulas from '../../data/formulas.json';
import { catalog } from '../../data';
import { href } from '../../lib/router';
import { evalExpression } from '../../lib/answer/parser';
import { TeX } from '../TeX';

const CALC_KEYS = ['7', '8', '9', '/', 'sqrt(', '4', '5', '6', '*', '^', '1', '2', '3', '-', 'pi', '0', '.', '(', ')', '+'];

function Calculator() {
  const [expr, setExpr] = useState('');
  const [result, setResult] = useState<string>('');
  const evaluate = () => {
    try {
      const v = evalExpression(expr);
      setResult(String(parseFloat(v.toPrecision(10))));
    } catch (e) {
      setResult(`Error: ${(e as Error).message}`);
    }
  };
  return (
    <div className="calc">
      <input className="answer-text calc-display" value={expr} onChange={(e) => setExpr(e.target.value)} placeholder="type or tap…" aria-label="calculator expression" />
      <div className="calc-result">{result || '\u00A0'}</div>
      <div className="calc-grid">
        {CALC_KEYS.map((k) => (
          <button key={k} type="button" className="btn" onClick={() => setExpr((e) => e + k)}>{k}</button>
        ))}
        <button type="button" className="btn" onClick={() => setExpr('')}>C</button>
        <button type="button" className="btn" onClick={() => setExpr((e) => e.slice(0, -1))}>⌫</button>
        <button type="button" className="btn primary" onClick={evaluate}>=</button>
      </div>
      <p className="visual-note">Uses the same safe parser as the answer checker (no eval). Supports sqrt(), pi, ^, fractions.</p>
    </div>
  );
}

function Scratchpad() {
  const [text, setText] = useState(() => localStorage.getItem('cg-scratchpad') ?? '');
  const update = (v: string) => {
    setText(v);
    localStorage.setItem('cg-scratchpad', v);
  };
  return (
    <div>
      <textarea className="scratchpad" value={text} onChange={(e) => update(e.target.value)} placeholder="Rough working, notes, anything… (saved on this device)" aria-label="scratchpad" />
      <button type="button" className="btn" onClick={() => update('')}>Clear</button>
    </div>
  );
}

function FormulaSheet() {
  const [subject, setSubject] = useState(catalog.subjects[0].id);
  const list = (formulas as Record<string, { name: string; tex: string }[]>)[subject] ?? [];
  return (
    <div>
      <select value={subject} onChange={(e) => setSubject(e.target.value)} aria-label="formula subject">
        {catalog.subjects.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
      </select>
      <div className="formula-list">
        {list.map((f, i) => (
          <div key={i} className="formula-item">
            <span className="formula-name">{f.name}</span>
            <TeX block>{`$${f.tex}$`}</TeX>
          </div>
        ))}
      </div>
    </div>
  );
}

export function ToolsPage() {
  const [tab, setTab] = useState<'formulas' | 'calc' | 'scratch'>('formulas');
  return (
    <div className="page">
      <nav className="breadcrumb"><a href={href.home()}>Home</a> / Tools</nav>
      <h1>Study tools</h1>
      <div className="circuit-toggle">
        <button type="button" className={`chip-btn ${tab === 'formulas' ? 'active' : ''}`} onClick={() => setTab('formulas')}>Formula sheet</button>
        <button type="button" className={`chip-btn ${tab === 'calc' ? 'active' : ''}`} onClick={() => setTab('calc')}>Calculator</button>
        <button type="button" className={`chip-btn ${tab === 'scratch' ? 'active' : ''}`} onClick={() => setTab('scratch')}>Scratchpad</button>
      </div>
      {tab === 'formulas' && <FormulaSheet />}
      {tab === 'calc' && <Calculator />}
      {tab === 'scratch' && <Scratchpad />}
    </div>
  );
}