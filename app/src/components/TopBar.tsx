import { SUBJECTS, type SubjectId } from '../subjects'
import { SearchBox } from './SearchBox'
import { Icon } from './Icons'

interface Props {
  subjectId: SubjectId
  onSubject: (id: SubjectId) => void
}

export function TopBar({ subjectId, onSubject }: Props) {
  return (
    <header className="topbar">
      <div className="brand">
        <span className="brand__mark">
          <Icon name="cube" size={16} />
        </span>
        <span className="brand__name">Anatomica</span>
      </div>
      <div className="segmented" role="tablist" aria-label="Subject">
        {SUBJECTS.map((s) => (
          <button
            key={s.id}
            role="tab"
            aria-selected={s.id === subjectId}
            className={s.id === subjectId ? 'is-active' : ''}
            onClick={() => onSubject(s.id)}
          >
            {s.label}
          </button>
        ))}
      </div>
      <SearchBox />
    </header>
  )
}
