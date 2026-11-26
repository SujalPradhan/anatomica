export type Vec3 = [number, number, number];

export interface Group {
  id: string;
  name: string;
  color: string;
  description: string;
}

export interface Part {
  id: string;
  mesh: string;
  name: string;
  group: string;
  parent: string | null;
  description: string | null;
  facts: string[];
  center: Vec3;
  explode: Vec3;
  layer: number;
  drill?: LevelId;
}

export type RootId = 'body' | 'plane' | 'cell' | 'earth' | 'solar';

export type LevelId =
  | 'head'
  | 'eye'
  | 'retina'
  | 'rod'
  | 'brain'
  | 'cortex'
  | 'neuron'
  | 'synapse'
  | 'heart'
  | 'heartwall'
  | 'myocyte'
  | 'sarcomere';

export type SubjectKey = RootId | LevelId;

export interface Manifest {
  subject: SubjectKey;
  parentLevel?: SubjectKey;
  scale?: string;
  title: string;
  model: string;
  units: 'meters';
  up: 'y';
  attribution: string;
  groups: Group[];
  parts: Part[];
}
