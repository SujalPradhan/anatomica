import { Icon } from './Icons'

interface Props {
  label: string
  error?: string
  onRetry: () => void
}

export function EmptyState({ label, error, onRetry }: Props) {
  return (
    <div className="empty">
      <div className="empty__card">
        <div className="empty__icon">
          <Icon name="sparkle" size={22} />
        </div>
        <h2>{error ? 'Something went wrong' : 'Model is still being built'}</h2>
        <p className="muted">
          {error
            ? `The ${label.toLowerCase()} model could not be loaded. ${error}`
            : `The ${label.toLowerCase()} model is not ready yet. Check back soon, or try another subject.`}
        </p>
        <button className="btn" onClick={onRetry}>
          <Icon name="reset" /> Check again
        </button>
      </div>
    </div>
  )
}
