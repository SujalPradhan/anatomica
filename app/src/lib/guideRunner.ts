import type { GuideAction, GuideStep } from '../guide'
import { useStore } from '../store'
import { enter, up, waitReady } from './nav'

export async function runAction(a: GuideAction): Promise<void> {
  const s = useStore.getState()
  const index = s.index
  const known = (id: string) => !!index?.parts.get(id)
  const group = (id: string) => !!index?.groups.has(id)
  switch (a.type) {
    case 'select':
      if (known(a.id)) s.select(a.id, { reveal: true })
      break
    case 'focus':
      if (known(a.id)) s.select(a.id, { reveal: true, focus: true })
      break
    case 'isolate':
      if (known(a.id)) {
        if (s.isolatedId !== a.id) s.isolate(a.id)
        s.select(a.id, { focus: true })
      }
      break
    case 'clear':
      useStore.setState({ selectedId: null, isolatedId: null })
      break
    case 'home':
      s.requestView('home')
      break
    case 'explode':
      if (s.playing) s.setPlaying(false)
      s.setExplode(Math.min(1, Math.max(0, a.value)))
      break
    case 'peel': {
      const max = Math.max(0, (index?.layers.length ?? 1) - 1)
      s.setPeel(Math.min(max, Math.max(0, Math.round(a.value))))
      break
    }
    case 'soloGroup': {
      if (!group(a.group) || !index) break
      const others = [...index.groups.keys()].filter((k) => k !== a.group)
      useStore.setState({ hiddenGroups: new Set(others), isolatedId: null })
      break
    }
    case 'showGroup':
      if (group(a.group)) s.setGroupHidden(a.group, false)
      break
    case 'hideGroup':
      if (group(a.group)) s.setGroupHidden(a.group, true)
      break
    case 'showAll':
      s.showAll()
      break
    case 'enter':
      if (known(a.id) && (await enter(a.id, 'guide'))) await settle()
      break
    case 'up':
      if (s.path.length > 1 && (await up('guide'))) await settle()
      break
  }
}

async function settle() {
  await waitReady()
  await new Promise((r) => window.setTimeout(r, 160))
}

export async function applyStep(step: GuideStep, live: () => boolean = () => true) {
  for (const a of step.actions ?? []) {
    if (!live()) return
    await runAction(a)
  }
}
