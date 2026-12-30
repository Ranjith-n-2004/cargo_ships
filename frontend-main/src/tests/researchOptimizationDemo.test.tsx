import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { AppShell } from '../App';
import { apiClient } from '../services/apiClient';

describe('simulated research optimization workflow', () => {
  afterEach(() => vi.restoreAllMocks());

  it('posts only to the separate research endpoint and labels returned values SIMULATED', async () => {
    const user = userEvent.setup();
    apiClient.setBaseUrl('http://localhost:8000/api');
    const run = {
      id: 'research-run-1', algorithm: 'MO-QPSO', status: 'Completed', dataClassification: 'SIMULATED', operationalUse: false,
      createdAt: '2026-12-09T10:00:00Z',
      inputConfiguration: { mode: 'SIMULATED', populationSize: 12, maxIterations: 10, randomSeed: 20261208, objectives: ['Fuel_kg', 'CO2_kg', 'Cost_INR', 'Duration_hours'] },
      objectives: ['Fuel_kg', 'CO2_kg', 'Cost_INR', 'Duration_hours'],
      solutions: [{ solutionIndex: 1, fuelConsumptionKg: 100, co2EmissionsKg: 300, voyageCost: 5000, currency: 'INR', durationHours: 12, feasible: true, assignments: [{ voyageId: 'VOY001', vesselId: 'V001' }] }],
      provenance: { notebook: 'Phase_9.ipynb', notebookCell: 13, dataset: 'Phase_9 simulated data', datasetType: 'SIMULATED_PHASE_8_FLEET_DATA', realWorldValidation: false, randomSeed: 20261208, populationSize: 12, maxIterations: 10, objectiveEvaluationBudget: 120, actualObjectiveEvaluations: 120, notebookValidationPassed: true },
    };
    const calls: Array<{ url: string; method: string; body?: string }> = [];
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input);
      calls.push({ url, method: init?.method || 'GET', body: init?.body as string | undefined });
      const payload = url.endsWith('/research-runs/') && init?.method === 'POST' ? run : [];
      return new Response(JSON.stringify(payload), { status: url.endsWith('/research-runs/') && init?.method === 'POST' ? 201 : 200, headers: { 'Content-Type': 'application/json' } });
    });

    render(<AppShell initialModule="research-demo" />);
    await user.click(await screen.findByRole('button', { name: /Run simulated algorithm/i }));
    await waitFor(() => expect(screen.getByText('SIMULATED')).toBeInTheDocument());
    expect(screen.getByText(/from the simulated fleet/i)).toBeInTheDocument();
    const post = calls.find((call) => call.method === 'POST');
    expect(post?.url).toContain('/optimization/research-runs/');
    expect(JSON.parse(post?.body || '{}')).toMatchObject({ algorithm: 'MO-QPSO', populationSize: 12, maxIterations: 10 });
    expect(calls.some((call) => call.method === 'POST' && call.url.endsWith('/optimization/runs/'))).toBe(false);
  });
});
