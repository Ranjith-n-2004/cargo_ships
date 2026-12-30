import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { AppShell } from '../App';
import { apiClient } from '../services/apiClient';
import { ModuleId } from '../types/fleet';

function mockEmptyJsonBackend() {
  apiClient.setBaseUrl('http://localhost:8000/api');
  return vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
    const url = String(input);
    const body = url.includes('/dashboard/summary/')
      ? {
          totalVessels: 0,
          activeVoyages: 0,
          registeredCargo: 0,
          predictedFuelConsumptionKg: 0,
          co2EmissionsKg: 0,
          fuelExpenditure: 0,
          currency: 'USD',
          optimizationStatus: 'Idle',
          recentVoyages: [],
          vesselAvailability: [],
          fuelAnalytics: [],
          emissionAnalytics: [],
          voyagePerformance: [],
        }
      : url.includes('/accounting/summary/')
        ? {
            totalFuelKg: 0,
            averageFuelPricePerTonne: 0,
            totalFuelExpenditure: 0,
            currency: 'USD',
            totalCo2EmissionsKg: 0,
            voyageCount: 0,
          }
        : [];

    return new Response(JSON.stringify(body), {
      status: 200,
      headers: { 'Content-Type': 'application/json' },
    });
  });
}

describe('Empty-State Verification Across Modules', () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  const emptyCases: Array<{ module: ModuleId; expectedText: RegExp }> = [
    { module: 'vessels', expectedText: /No vessels registered yet/i },
    { module: 'cargo', expectedText: /No cargo records available/i },
    { module: 'voyages', expectedText: /No voyages created yet/i },
    { module: 'routes', expectedText: /No route alternatives loaded/i },
    { module: 'fuel-prediction', expectedText: /Manual fuel prediction/i },
    { module: 'emissions-cost', expectedText: /Run a fleet comparison or voyage prediction/i },
    { module: 'weather', expectedText: /No weather records available/i },
    { module: 'ais', expectedText: /No AIS position records available/i },
    { module: 'optimization', expectedText: /Saved fleet comparison/i },
    { module: 'research-demo', expectedText: /No simulated research run available/i },
    { module: 'pareto', expectedText: /Run a saved fleet comparison/i },
    { module: 'benchmarking', expectedText: /No benchmark results available/i },
    { module: 'reports', expectedText: /No reports generated yet/i },
  ];

  it.each(emptyCases)(
    'displays proper empty state for $module when backend returns empty arrays',
    async ({ module, expectedText }) => {
      mockEmptyJsonBackend();
      render(<AppShell initialModule={module} />);

      await waitFor(() => {
        expect(screen.getAllByText(expectedText).length).toBeGreaterThan(0);
      });
    },
  );

  it('keeps dashboard metrics strictly empty when no backend is configured', async () => {
    render(<AppShell initialModule="dashboard" />);
    await waitFor(() => {
      expect(screen.getAllByText(/Connection unavailable/i).length).toBeGreaterThan(0);
    });
    expect(screen.queryByText(/Configure API|Django|backend/i)).not.toBeInTheDocument();
    expect(screen.getByLabelText('Key fleet metrics')).toBeEmptyDOMElement();
  });

  it('hides Report export buttons when no report data exists', async () => {
    mockEmptyJsonBackend();
    render(<AppShell initialModule="reports" />);

    await waitFor(() => {
      expect(screen.getByText(/No reports generated yet/i)).toBeInTheDocument();
    });
    expect(screen.queryByRole('button', { name: /Export CSV/i })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Export JSON/i })).not.toBeInTheDocument();
  });

  it('navigates from Dashboard Add Vessel button to Vessels create modal', async () => {
    const user = userEvent.setup();
    render(<AppShell initialModule="dashboard" />);

    await user.click(screen.getByRole('button', { name: /Add Vessel/i }));
    await waitFor(() => {
      expect(screen.getByRole('dialog')).toBeInTheDocument();
    });
    expect(screen.getByRole('heading', { name: /Add Cargo Vessel/i })).toBeInTheDocument();
  });
});
