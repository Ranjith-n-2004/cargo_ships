import { render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it, vi } from 'vitest';
import { AppShell } from '../App';
import { apiClient } from '../services/apiClient';

describe('Forms, Validation, and Modal Dialog Behavior', () => {
  it('validates Login form fields and toggles password visibility', async () => {
    const user = userEvent.setup();
    render(<AppShell initialModule="login" />);

    const main = screen.getByRole('main');
    await user.click(within(main).getByRole('button', { name: /Sign In/i }));
    expect(screen.getByText(/Enter your email address or username/i)).toBeInTheDocument();
    expect(screen.getByText(/Enter your password/i)).toBeInTheDocument();

    const passwordInput = screen.getByLabelText(/Password/i, { selector: 'input' });
    expect(passwordInput).toHaveAttribute('type', 'password');

    await user.click(screen.getByRole('button', { name: /Show password/i }));
    expect(passwordInput).toHaveAttribute('type', 'text');
  });

  it('offers registration and validates new account fields', async () => {
    const user = userEvent.setup();
    render(<AppShell initialModule="login" />);

    await user.click(screen.getByRole('button', { name: /Create an account/i }));
    expect(screen.getByRole('heading', { name: /Create Your Fleet Account/i })).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: /^Create Account$/i }));
    expect(screen.getByText(/Enter your full name/i)).toBeInTheDocument();
    expect(screen.getByText(/Choose a username/i)).toBeInTheDocument();
    expect(screen.getByText(/Enter your email address/i)).toBeInTheDocument();
    expect(screen.getByText(/Password must be at least 8 characters/i)).toBeInTheDocument();
  });

  it('validates Vessel Add form before submission', async () => {
    const user = userEvent.setup();
    render(<AppShell initialModule="vessels" />);

    await waitFor(() => {
      expect(screen.getAllByRole('button', { name: /Add Vessel/i }).length).toBeGreaterThan(0);
    });

    await user.click(screen.getAllByRole('button', { name: /Add Vessel/i })[0]);
    expect(screen.getByRole('dialog')).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: /Register Vessel/i }));
    expect(screen.getByText(/Vessel ID is required/i)).toBeInTheDocument();
    expect(screen.getByText(/Vessel name is required/i)).toBeInTheDocument();
    expect(screen.getByText(/Deadweight tonnage must be greater than 0/i)).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: /Cancel/i }));
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
  });

  it('validates Cargo Add form required inputs', async () => {
    const user = userEvent.setup();
    render(<AppShell initialModule="cargo" />);

    await user.click(screen.getAllByRole('button', { name: /Add Cargo/i })[0]);
    await user.click(screen.getByRole('button', { name: /Register Cargo/i }));

    expect(screen.getByText(/Cargo ID is required/i)).toBeInTheDocument();
    expect(screen.getByText(/Cargo type is required/i)).toBeInTheDocument();
    expect(screen.getByText(/Origin port or terminal is required/i)).toBeInTheDocument();
  });

  it('keeps live route and fuel execution disabled until operational readiness is verified', async () => {
    const user = userEvent.setup();
    apiClient.setBaseUrl('http://localhost:8000/api');
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input);
      const body = url.includes('/routes/research-summary/')
        ? { dataClassification: 'RESEARCH', operationallyValidated: false, routeId: 'ROUTE_00057', origin: 'Port Everglades', destination: 'Nassau', aisEvidenceClass: 'REPEATED', aisTransitionCount: 4, uniqueVessels: 2, graphPathStatus: 'MULTI_NODE_PATH', graphPathNodeCount: 6, selectedGraphPathDistanceNm: 177.1, originPortAccessStatus: 'LAND_INTERSECTION', destinationPortAccessStatus: 'LAND_INTERSECTION', navigablePortToPortDistanceNm: null, selectionStatus: 'PROVISIONAL', optimizationEligibility: 'NOT_YET_APPROVED', limitation: 'Port access unresolved.', evaluatedAt: '2026-12-07' }
        : url.includes('/predictions/fuel/readiness/')
          ? { status: 'blocked', predictionAvailable: false, summary: 'Blocked', features: [], models: { XGBoost: { artifact: 'verified', operationallyAvailable: false }, MLP: { artifact: 'unavailable', operationallyAvailable: false } }, blockers: ['Provider data unavailable.'] }
          : [];
      return new Response(JSON.stringify(body), { status: 200, headers: { 'Content-Type': 'application/json' } });
    });
    render(<AppShell initialModule="routes" />);

    expect(screen.getByRole('button', { name: /Operational route planning unavailable/i })).toBeDisabled();
    expect(screen.getByRole('heading', { name: /Saved AIS route evaluation/i })).toBeInTheDocument();

    const fuelNav = screen.getByRole('button', { name: /Fuel Prediction/i });
    await user.click(fuelNav);
    expect(await screen.findByRole('button', { name: /Prediction unavailable until readiness checks pass/i })).toBeDisabled();
    expect(screen.queryByLabelText(/Vessel Speed/i)).not.toBeInTheDocument();
  });

  it('validates Settings URL format and updates theme class', async () => {
    const user = userEvent.setup();
    render(<AppShell initialModule="settings" />);

    const urlInput = screen.getByLabelText(/Django REST API Base URL/i);
    await user.clear(urlInput);
    await user.type(urlInput, 'ftp://localhost:8000/api');
    expect(urlInput).toHaveValue('ftp://localhost:8000/api');
    await user.click(screen.getByRole('button', { name: /Save Settings/i }));

    expect(screen.getByText(/URL must use http:\/\/ or https:\/\//i)).toBeInTheDocument();

    await user.clear(urlInput);
    await user.selectOptions(screen.getByLabelText(/Theme Preference/i), 'dark');
    await user.click(screen.getByRole('button', { name: /Save Settings/i }));

    expect(document.documentElement.classList.contains('dark')).toBe(true);
  });
});
