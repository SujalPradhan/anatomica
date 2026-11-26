import type { Manifest } from './manifest';

export type GuideAction =
  | { type: 'select'; id: string }
  | { type: 'focus'; id: string }
  | { type: 'isolate'; id: string }
  | { type: 'clear' }
  | { type: 'home' }
  | { type: 'explode'; value: number }
  | { type: 'peel'; value: number }
  | { type: 'soloGroup'; group: string }
  | { type: 'showGroup'; group: string }
  | { type: 'hideGroup'; group: string }
  | { type: 'showAll' }
  | { type: 'enter'; id: string }
  | { type: 'up' };

export interface GuideStep {
  say: string;
  actions: GuideAction[];
}

export interface GuideMessage {
  role: 'user' | 'guide';
  content: string;
}

export interface GuideState {
  selectedId: string | null;
  explode: number;
  peel: number;
  hiddenGroups: string[];
  path: Manifest['subject'][];
}

export interface GuideRequest {
  subject: Manifest['subject'];
  mode: 'tour' | 'chat' | 'dive';
  focusId?: string;
  messages: GuideMessage[];
  state: GuideState;
}

export interface GuideResponse {
  steps: GuideStep[];
  model: string;
}

export interface GuideError {
  error: string;
}
