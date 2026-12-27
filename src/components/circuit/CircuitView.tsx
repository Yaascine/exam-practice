import { useState } from 'react';
import {
  Wire,
  Dot,
  Terminal,
  ResistorV,
  Ground,
  SupplyArrow,
  CapV,
  CapH,
  Nmos,
  Npn,
  CurrentArrow,
  Label
} from './symbols';

function Sub({
  x,
  y,
  main,
  sub,
  rest,
  anchor = 'start',
  accent = false,
  size = 12
}: {
  x: number;
  y: number;
  main: string;
  sub: string;
  rest?: string;
  anchor?: 'start' | 'middle' | 'end';
  accent?: boolean;
  size?: number;
}) {
  return (
    <Label x={x} y={y} anchor={anchor} accent={accent} size={size}>
      {main}
      <tspan dy="3" fontSize="9">
        {sub}
      </tspan>
      {rest ? <tspan dy="-3">{rest}</tspan> : null}
    </Label>
  );
}

function NmosDividerBias({ params, solved }: { params: Record<string, number>; solved: Set<string> }) {
  const fmt = (v: number, unit: string) => {
    const a = Math.abs(v);
    const scale = a >= 1e6 ? 1e6 : a >= 1e3 ? 1e3 : a >= 1 ? 1 : a >= 1e-3 ? 1e-3 : 1e-6;
    const pre = scale === 1e6 ? 'M' : scale === 1e3 ? 'k' : scale === 1 ? '' : scale === 1e-3 ? 'm' : 'µ';
    return `${parseFloat((v / scale).toPrecision(4))} ${pre}${unit}`;
  };
  const { VDD, R1, R2, RD, RS } = params;
  return (
    <svg viewBox="0 0 440 340" role="img" aria-label="NMOS voltage-divider bias circuit" className="circuit-svg">
      <title>
        NMOS with voltage-divider bias: R1 from VDD to gate, R2 from gate to ground, RD in the drain,
        RS bypassed by CS in the source. Input couples through C1; output at the drain.
      </title>
      {/* supply rail */}
      <Wire d="M 120 30 L 240 30" />
      <SupplyArrow x={180} y={30} />
      <Sub x={180} y={12} main="V" sub="DD" rest={` = ${fmt(VDD, 'V')}`} anchor="middle" />

      {/* gate divider */}
      <ResistorV x={120} y1={30} y2={170} />
      <Sub x={100} y={92} main="R" sub="1" anchor="end" />
      <Label x={100} y={108} anchor="end">{fmt(R1, 'Ω')}</Label>
      <ResistorV x={120} y1={170} y2={300} />
      <Sub x={100} y={228} main="R" sub="2" anchor="end" />
      <Label x={100} y={244} anchor="end">{fmt(R2, 'Ω')}</Label>
      <Ground x={120} y={300} />
      <Dot x={120} y={170} />

      {/* input coupling */}
      <Terminal x={30} y={170} />
      <Sub x={30} y={150} main="v" sub="in" anchor="middle" />
      <Wire d="M 33 170 L 60 170" />
      <CapH x={64} y={170} />
      <Wire d="M 68 170 L 120 170" />
      <Sub x={64} y={146} main="C" sub="1" anchor="middle" />

      {/* transistor */}
      <Wire d="M 120 170 L 200 170" />
      <Nmos x={200} y={170} />
      <Sub x={256} y={172} main="M" sub="1" />

      {/* drain branch */}
      <ResistorV x={240} y1={30} y2={120} />
      <Sub x={258} y={68} main="R" sub="D" />
      <Label x={258} y={84}>{fmt(RD, 'Ω')}</Label>
      <Wire d="M 240 120 L 240 146" />
      <Dot x={240} y={120} />
      <Wire d="M 240 120 L 330 120" />
      <Terminal x={330} y={120} />
      <Sub x={330} y={100} main="v" sub="out" anchor="middle" />

      {/* source branch */}
      <Wire d="M 240 194 L 240 230" />
      <Dot x={240} y={230} />
      <ResistorV x={240} y1={230} y2={300} />
      <Sub x={222} y={258} main="R" sub="S" anchor="end" />
      <Label x={222} y={274} anchor="end">{fmt(RS, 'Ω')}</Label>
      <Ground x={240} y={300} />

      {/* bypass capacitor */}
      <Wire d="M 240 230 L 300 230" />
      <Wire d="M 300 230 L 300 248" />
      <CapV x={300} y={252} />
      <Wire d="M 300 256 L 300 300" />
      <Wire d="M 300 300 L 240 300" />
      <Sub x={322} y={250} main="C" sub="S" />
      <Label x={322} y={266} size={10}>bypass</Label>

      {/* solved annotations — only for levels already answered */}
      {solved.has('l1') && <Sub x={132} y={162} main="V" sub="G" rest=" = 4 V" accent />}
      {solved.has('l2') && (
        <g>
          <CurrentArrow x={248} y={128} />
          <Sub x={256} y={140} main="I" sub="D" rest=" = 0.5 mA" accent />
        </g>
      )}
      {solved.has('l3') && (
        <g>
          <Sub x={252} y={112} main="V" sub="D" rest=" = 7 V" accent />
          <Sub x={252} y={222} main="V" sub="S" rest=" = 2 V" accent />
          <Sub x={330} y={140} main="V" sub="DS" rest=" = 5 V · sat" accent />
        </g>
      )}
      {solved.has('l4') && <Sub x={256} y={188} main="g" sub="m" rest=" = 1 mS" accent />}
      {solved.has('l5') && <Sub x={330} y={156} main="A" sub="v" rest=" = −6" accent />}
      {solved.has('l6') && <Sub x={258} y={96} main="R" sub="D,max" rest=" = 14 kΩ" accent />}
    </svg>
  );
}

function NmosDividerBiasSmallSignal({ solved }: { solved: Set<string> }) {
  return (
    <svg viewBox="0 0 440 260" role="img" aria-label="Small-signal equivalent circuit" className="circuit-svg">
      <title>
        Small-signal model: gate open (no gate current), transconductance current source gm·vgs from
        drain to source, RD from drain to AC ground, source grounded through the bypass capacitor.
      </title>
      {/* input / gate */}
      <Terminal x={30} y={120} />
      <Sub x={30} y={100} main="v" sub="in" anchor="middle" />
      <Wire d="M 33 120 L 200 120" />
      <line x1={200} y1={100} x2={200} y2={140} stroke="currentColor" strokeWidth="1.5" />
      <Sub x={222} y={108} main="v" sub="gs" rest=" (+ at gate)" size={11} />
      <Label x={150} y={140} size={10}>gate: no current</Label>

      {/* drain node + RD to AC ground */}
      <Dot x={280} y={90} />
      <ResistorV x={280} y1={20} y2={90} />
      <Sub x={296} y={52} main="R" sub="D" rest=" = 6 kΩ" />
      <g transform="rotate(180 280 20)">
        <Ground x={280} y={12} />
      </g>
      <Label x={300} y={16} size={10}>AC ground</Label>

      {/* controlled current source */}
      <Wire d="M 280 90 L 280 122" />
      <circle cx={280} cy={140} r={18} fill="none" stroke="currentColor" strokeWidth="1.5" />
      <g stroke="currentColor" strokeWidth="1.5" fill="currentColor">
        <line x1={280} y1={130} x2={280} y2={146} />
        <path d="M 276.5 142 L 280 149 L 283.5 142" stroke="none" />
      </g>
      <Wire d="M 280 158 L 280 190" />
      <Sub x={306} y={144} main="g" sub="m" rest="·v" />
      <Sub x={330} y={144} main="" sub="gs" />
      {solved.has('l4') && <Sub x={306} y={160} main="g" sub="m" rest=" = 1 mS" accent />}
      <Ground x={280} y={190} />
      <Label x={300} y={205} size={10}>source (bypassed)</Label>

      {/* output */}
      <Wire d="M 280 90 L 370 90" />
      <Terminal x={370} y={90} />
      <Sub x={370} y={70} main="v" sub="out" anchor="middle" />
      {solved.has('l5') && (
        <g>
          <Sub x={370} y={112} main="A" sub="v" rest=" = −6" accent anchor="middle" />
          <Label x={280} y={240} anchor="middle" accent>v_out = −g_m·R_D·v_in</Label>
        </g>
      )}
    </svg>
  );
}

function CeStage({ params }: { params: Record<string, number> }) {
  const fmt = (v: number, unit: string) => {
    if (v === undefined) return '';
    const a = Math.abs(v);
    const scale = a >= 1e6 ? 1e6 : a >= 1e3 ? 1e3 : 1;
    const pre = scale === 1e6 ? 'M' : scale === 1e3 ? 'k' : '';
    return `${parseFloat((v / scale).toPrecision(4))} ${pre}${unit}`;
  };
  const { VCC = 10, R1 = 40000, R2 = 10000, RC = 4000, RE = 1000 } = params;
  return (
    <svg viewBox="0 0 440 340" role="img" aria-label="Common-emitter stage with voltage-divider bias" className="circuit-svg">
      <title>BJT common-emitter stage: R1/R2 base divider, RC in the collector, RE in the emitter (bypassed), input through C1, output at the collector.</title>
      <Wire d="M 120 30 L 240 30" />
      <SupplyArrow x={180} y={30} />
      <Sub x={180} y={12} main="V" sub="CC" rest={` = ${fmt(VCC, 'V')}`} anchor="middle" />
      <ResistorV x={120} y1={30} y2={170} />
      <Sub x={100} y={92} main="R" sub="1" anchor="end" />
      <Label x={100} y={108} anchor="end">{fmt(R1, 'Ω')}</Label>
      <ResistorV x={120} y1={170} y2={300} />
      <Sub x={100} y={228} main="R" sub="2" anchor="end" />
      <Label x={100} y={244} anchor="end">{fmt(R2, 'Ω')}</Label>
      <Ground x={120} y={300} />
      <Dot x={120} y={170} />
      <Terminal x={30} y={170} />
      <Sub x={30} y={150} main="v" sub="in" anchor="middle" />
      <Wire d="M 33 170 L 60 170" />
      <CapH x={64} y={170} />
      <Wire d="M 68 170 L 120 170" />
      <Sub x={64} y={146} main="C" sub="1" anchor="middle" />
      <Wire d="M 120 170 L 200 170" />
      <Npn x={200} y={170} />
      <Sub x={256} y={172} main="Q" sub="1" />
      <ResistorV x={240} y1={30} y2={120} />
      <Sub x={258} y={68} main="R" sub="C" />
      <Label x={258} y={84}>{fmt(RC, 'Ω')}</Label>
      <Wire d="M 240 120 L 240 146" />
      <Dot x={240} y={120} />
      <Wire d="M 240 120 L 330 120" />
      <Terminal x={330} y={120} />
      <Sub x={330} y={100} main="v" sub="out" anchor="middle" />
      <Wire d="M 240 194 L 240 230" />
      <Dot x={240} y={230} />
      <ResistorV x={240} y1={230} y2={300} />
      <Sub x={222} y={258} main="R" sub="E" anchor="end" />
      <Label x={222} y={274} anchor="end">{fmt(RE, 'Ω')}</Label>
      <Ground x={240} y={300} />
      <Wire d="M 240 230 L 300 230" />
      <Wire d="M 300 230 L 300 248" />
      <CapV x={300} y={252} />
      <Wire d="M 300 256 L 300 300" />
      <Wire d="M 300 300 L 240 300" />
      <Sub x={322} y={250} main="C" sub="E" />
      <Label x={322} y={266} size={10}>bypass</Label>
    </svg>
  );
}

export function CircuitView({
  circuit,
  params,
  solved
}: {
  circuit: string;
  params: Record<string, number>;
  solved: Set<string>;
}) {
  const [smallSignal, setSmallSignal] = useState(false);
  if (circuit === 'ce-stage') {
    return (
      <div className="circuit-wrap">
        <CeStage params={params} />
      </div>
    );
  }
  if (circuit !== 'nmos-divider-bias') return null;
  return (
    <div className="circuit-wrap">
      <div className="circuit-toggle">
        <button type="button" className={`chip-btn ${!smallSignal ? 'active' : ''}`} onClick={() => setSmallSignal(false)}>
          DC + AC circuit
        </button>
        <button type="button" className={`chip-btn ${smallSignal ? 'active' : ''}`} onClick={() => setSmallSignal(true)}>
          Small-signal view
        </button>
      </div>
      {smallSignal ? <NmosDividerBiasSmallSignal solved={solved} /> : <NmosDividerBias params={params} solved={solved} />}
    </div>
  );
}