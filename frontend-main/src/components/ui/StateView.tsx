import React from 'react';
import { AlertCircle, CloudOff, Inbox, Loader2, RefreshCw } from 'lucide-react';
import { UI_BUTTON_OUTLINE, UI_BUTTON_PRIMARY } from '../../theme/tokens';
import { DataState } from '../../types/fleet';

interface StateViewProps {
  state: DataState;
  emptyTitle?: string;
  emptyDescription?: string;
  emptyActionLabel?: string;
  onEmptyAction?: () => void;
  errorMessage?: string | null;
  offlineTitle?: string;
  offlineDescription?: string;
  onRetry?: () => void;
  compact?: boolean;
  children?: React.ReactNode;
}

export const StateView: React.FC<StateViewProps> = ({
  state,
  emptyTitle = 'No records available',
  emptyDescription = 'There are no records to display yet.',
  emptyActionLabel,
  onEmptyAction,
  errorMessage,
  offlineTitle = 'Connection unavailable',
  offlineDescription = 'Check your connection and try again.',
  onRetry,
  compact = false,
  children,
}) => {
  if (state === 'success') {
    return <>{children}</>;
  }

  const paddingClass = compact ? 'py-8 px-4' : 'py-14 px-6';

  if (state === 'loading') {
    return (
      <div
        role="status"
        aria-live="polite"
        className={`flex flex-col items-center justify-center text-center ${paddingClass} bg-[var(--bg-card)] border border-[var(--border-color)] rounded-lg`}
      >
        <Loader2 className="w-6 h-6 text-[#176B87] animate-spin mb-3" aria-hidden="true" />
        <p className="text-[15px] font-semibold text-[var(--text-primary)]">Loading records...</p>
      </div>
    );
  }

  if (state === 'offline') {
    return (
      <div
        role="region"
        aria-label={offlineTitle}
        className={`flex flex-col items-center justify-center text-center ${paddingClass} bg-[var(--bg-card)] border border-[var(--border-color)] rounded-lg`}
      >
        <div className="w-10 h-10 rounded-lg bg-[var(--bg-info)] flex items-center justify-center mb-3">
          <CloudOff className="w-5 h-5 text-[#176B87] dark:text-[#18A999]" aria-hidden="true" />
        </div>
        <h3 className="text-lg font-semibold text-[var(--text-primary)]">{offlineTitle}</h3>
        <p className="text-sm text-[var(--text-secondary)] mt-1.5 max-w-md leading-relaxed">
          {errorMessage || offlineDescription}
        </p>
        <div className="flex flex-wrap items-center justify-center gap-3 mt-4">
          {onRetry && (
            <button type="button" onClick={onRetry} className={UI_BUTTON_OUTLINE}>
              <RefreshCw className="w-4 h-4" aria-hidden="true" />
              Retry Connection
            </button>
          )}
          {emptyActionLabel && onEmptyAction && (
            <button type="button" onClick={onEmptyAction} className={UI_BUTTON_PRIMARY}>
              {emptyActionLabel}
            </button>
          )}
        </div>
      </div>
    );
  }

  if (state === 'error') {
    return (
      <div
        role="alert"
        className={`flex flex-col items-center justify-center text-center ${paddingClass} bg-[var(--bg-card)] border border-[#DC5252] rounded-lg`}
      >
        <div className="w-10 h-10 rounded-lg bg-[var(--bg-error)] flex items-center justify-center mb-3">
          <AlertCircle className="w-5 h-5 text-[#DC5252]" aria-hidden="true" />
        </div>
        <h3 className="text-lg font-semibold text-[var(--text-primary)]">Unable to load records</h3>
        <p className="text-sm text-[var(--text-secondary)] mt-1.5 max-w-md leading-relaxed">
          {errorMessage || 'We could not load your records. Please try again.'}
        </p>
        {onRetry && (
          <button type="button" onClick={onRetry} className={`mt-4 ${UI_BUTTON_OUTLINE}`}>
            <RefreshCw className="w-4 h-4" aria-hidden="true" />
            Try Again
          </button>
        )}
      </div>
    );
  }

  return (
    <div
      role="region"
      aria-label={emptyTitle}
      className={`flex flex-col items-center justify-center text-center ${paddingClass} bg-[var(--bg-card)] border border-[var(--border-color)] rounded-lg`}
    >
      <div className="w-10 h-10 rounded-lg bg-[var(--bg-elevated)] border border-[var(--border-color)] flex items-center justify-center mb-3">
        <Inbox className="w-5 h-5 text-[#7B8996]" aria-hidden="true" />
      </div>
      <h3 className="text-lg font-semibold text-[var(--text-primary)]">{emptyTitle}</h3>
      <p className="text-sm text-[var(--text-secondary)] mt-1.5 max-w-md leading-relaxed">
        {emptyDescription}
      </p>
      {emptyActionLabel && onEmptyAction && (
        <button type="button" onClick={onEmptyAction} className={`mt-4 ${UI_BUTTON_PRIMARY}`}>
          {emptyActionLabel}
        </button>
      )}
    </div>
  );
};
