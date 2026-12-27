import type { AnswerSpec } from '../lib/types';
import type { StudentInput } from '../lib/answer/checker';
import { previewInput } from '../lib/answer/checker';
import { DROPDOWN_PREFIXES } from '../lib/answer/parser';
import { TeX } from './TeX';

interface Props {
  spec: Exclude<AnswerSpec, { type: 'multi' }>;
  input: StudentInput;
  onChange: (input: StudentInput) => void;
  disabled?: boolean;
  label?: string;
  autoFocus?: boolean;
}

export function AnswerInput({ spec, input, onChange, disabled, label, autoFocus }: Props) {
  if (spec.type === 'choice') {
    return (
      <div className="answer-block">
        {label && (
          <div className="answer-label">
            <TeX>{label}</TeX>
          </div>
        )}
        <div className="choice-row" role="radiogroup" aria-label={label ?? 'answer'}>
          {spec.options.map((opt) => (
            <button
              key={opt}
              type="button"
              role="radio"
              aria-checked={input.text === opt}
              disabled={disabled}
              className={`chip-btn ${input.text === opt ? 'active' : ''}`}
              onClick={() => onChange({ text: opt, prefix: 'none' })}
            >
              {opt}
            </button>
          ))}
        </div>
      </div>
    );
  }

  const unit = spec.type === 'decimal' ? spec.unit : undefined;
  const preview = previewInput(spec, input);

  return (
    <div className="answer-block">
      {label && (
        <div className="answer-label">
          <TeX>{label}</TeX>
        </div>
      )}
      <div className="answer-row">
        <input
          type="text"
          inputMode="decimal"
          autoComplete="off"
          autoCapitalize="off"
          spellCheck={false}
          className="answer-text"
          placeholder="your answer"
          value={input.text}
          disabled={disabled}
          autoFocus={autoFocus}
          aria-label={label ? `${label} answer` : 'answer'}
          onChange={(e) => onChange({ ...input, text: e.target.value })}
        />
        <select
          className="answer-prefix"
          value={input.prefix}
          disabled={disabled}
          aria-label="prefix"
          onChange={(e) => onChange({ ...input, prefix: e.target.value })}
        >
          {DROPDOWN_PREFIXES.map((p) => (
            <option key={p} value={p}>
              {p}
            </option>
          ))}
        </select>
        <span className="answer-unit">{unit ?? (spec.type === 'integer' ? '' : '—')}</span>
      </div>
      <div className="answer-preview" aria-live="polite">
        {preview || '\u00A0'}
      </div>
    </div>
  );
}