import React, { useEffect, useState } from 'react';
import { CheckCircle2 } from 'lucide-react';
import { PageHeader } from '../components/layout/PageHeader';
import { FormField, inputBaseClass } from '../components/ui/FormField';
import { useApp } from '../context/AppContext';
import { UI_BUTTON_PRIMARY, UI_CARD } from '../theme/tokens';

export const SettingsPage: React.FC = () => {
  const { preferences, updatePreferences, addToast } = useApp();

  const [defaultPageSize, setDefaultPageSize] = useState(String(preferences.defaultPageSize));
  const [theme, setTheme] = useState(preferences.theme);

  useEffect(() => {
    setTheme(preferences.theme);
  }, [preferences.theme]);
  const [toastNotifications, setToastNotifications] = useState(preferences.toastNotifications);
  const handleSave = (e: React.FormEvent) => {
    e.preventDefault();
    updatePreferences({
      defaultPageSize: Number(defaultPageSize),
      theme,
      toastNotifications,
    });

    addToast({
      type: 'success',
      title: 'Settings saved',
      message: 'Your preferences have been saved.',
    });
  };

  return (
    <div className="space-y-6 max-w-3xl">
      <PageHeader title="Settings" description="Choose how Green Fleet looks and how you receive updates." />
      <form onSubmit={handleSave}>
        <section className={`${UI_CARD} p-5 space-y-4`}>
          <h2 className="text-xl font-semibold text-[var(--text-primary)]">
            Display and notifications
          </h2>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <FormField id="set-theme" label="Theme Preference">
              <select
                id="set-theme"
                value={theme}
                onChange={(e) => setTheme(e.target.value as 'light' | 'dark')}
                className={inputBaseClass}
              >
                <option value="light">Light Theme</option>
                <option value="dark">Dark Theme</option>
              </select>
            </FormField>

            <FormField id="set-page-size" label="Default Table Page Size">
              <select
                id="set-page-size"
                value={defaultPageSize}
                onChange={(e) => setDefaultPageSize(e.target.value)}
                className={inputBaseClass}
              >
                <option value="5">5 rows</option>
                <option value="10">10 rows</option>
                <option value="25">25 rows</option>
                <option value="50">50 rows</option>
              </select>
            </FormField>

          </div>

          <div className="space-y-2.5 pt-2 border-t border-[var(--border-color)] text-[13px] text-[var(--text-primary)]">
            <label className="flex items-center gap-2 cursor-pointer">
              <input
                type="checkbox"
                checked={toastNotifications}
                onChange={(e) => setToastNotifications(e.target.checked)}
                className="w-4 h-4 rounded border-[var(--border-color)] accent-[#27AE60]"
              />
              <span>Show notifications after actions</span>
            </label>
          </div>

          <div className="pt-2 flex justify-end">
            <button type="submit" className={UI_BUTTON_PRIMARY}>
              <CheckCircle2 className="w-4 h-4" aria-hidden="true" />
              <span>Save Settings</span>
            </button>
          </div>
        </section>
      </form>
    </div>
  );
};
