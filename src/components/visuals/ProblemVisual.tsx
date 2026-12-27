import type { Visual } from '../../lib/types';
import { CircuitView } from '../circuit/CircuitView';
import { GenericCircuit, type GenericData } from '../circuit/GenericCircuit';
import { DldVisual } from './DldVisual';
import { CalculusVisual } from './CalculusVisual';
import { DsaVisual } from './DsaVisual';
import { AiVisual } from './AiVisual';

export function ProblemVisual({
  visual,
  params,
  solved
}: {
  visual: Visual;
  params: Record<string, number>;
  solved: Set<string>;
}) {
  switch (visual.type) {
    case 'circuit':
      if (visual.circuit === 'generic') return <GenericCircuit data={visual as unknown as GenericData} />;
      return <CircuitView circuit={visual.circuit} params={params} solved={solved} />;
    case 'dld':
      return <DldVisual visual={visual} solved={solved} />;
    case 'calculus':
      return <CalculusVisual visual={visual} solved={solved} />;
    case 'dsa':
      return <DsaVisual visual={visual} solved={solved} />;
    case 'ai':
      return <AiVisual visual={visual} solved={solved} />;
    default:
      return null;
  }
}