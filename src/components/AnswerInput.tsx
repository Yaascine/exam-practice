import type { AnswerSpec } from '../lib/types';
import type { StudentInput } from '../lib/answer/checker';
import { previewInput } from '../lib/answer/checker';
import { DROPDOWN_PREFIXES } from '../lib/answer/parser';
import { TeX } from './TeX';

type Single = Exclude<AnswerSpec, { type: 'multi' } | { type: 'vector' }>;

interface Props {
  spec: Single;
  input: StudentInput;
  onChange: (input: StudentInput) => void;
  disabled?: boolean;
  label?: string;
  autoFocus?: boolean;
}

const TEXT_TYPES = ['boolean', 'expression', 'sequence', 'complexity'];

export function AnswerInput({ spec, input, onChange, disabled, label, autoFocus }: Props) {
  const labelEl = label ? (
    <div className="answer-label">
      <TeX>{label}</TeX>
    </div>
  ) : null;

  if (spec.type === 'choice') {
    return (
      <div className="answer-block">
        {labelEl}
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

  const preview = previewInput(spec, input);
  const isText = TEXT_TYPES.includes(spec.type);
  const unit = spec.type === 'decimal' ? spec.unit : undefined;
  const placeholder =
    spec.type === 'boolean'
      ? "e.g. A'B + AB'"
      : spec.type === 'expression'
        ? 'e.g. 2x*y + y^2'
        : spec.type === 'sequence'
          ? 'e.g. A, B, D, C'
          : spec.type === 'complexity'
            ? 'e.g. O(n log n)'
            : 'your answer';

  return (
    <div className="answer-block">
      {labelEl}
      <div className="answer-row">
        <input
          type="text"
          inputMode={isText ? 'text' : 'decimal'}
          autoComplete="off"
          autoCapitalize="off"
          spellCheck={false}
          className="answer-text"
          placeholder={placeholder}
          value={input.text}
          disabled={disabled}
          autoFocus={autoFocus}
          aria-label={label ? `${label} answer` : 'answer'}
          onChange={(e) => onChange({ ...input, text: e.target.value })}
        />
        {!isText && (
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
        )}
        {!isText && <span className="answer-unit">{unit ?? (spec.type === 'integer' ? '' : '—')}</span>}
      </div>
      <div className="answer-preview" aria-live="polite">
        {preview || '\u00A0'}
      </div>
    </div>
  );
}