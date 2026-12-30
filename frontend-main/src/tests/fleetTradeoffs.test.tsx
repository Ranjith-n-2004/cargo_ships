import React from 'react';
import { expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { AppProvider } from '../context/AppContext';
import { FleetTradeoffs, recommend } from '../modules/FleetTradeoffs';

const plans = [7700, 8400, 9600].map((fuel, i) => ({
  fuel, hours: [14, 140 / 12, 10][i], cost: fuel * 80, co2: fuel * 3, pareto: true,
  assignments: [{ fuel, cost: fuel * 80, co2: fuel * 3, hours: [14, 140 / 12, 10][i], price: 80, factor: 3, fuelType: 'VLSFO', voyage: 'VOY001', vessel: String(i), name: ['Horizon', 'Coastal', 'Ocean'][i] }],
  foundBy: ['QIEA', 'MO-QPSO'],
}));

it('uses only exact Pareto candidates and handles ties and singletons', () => {
  const dominated = { ...plans[0], pareto: false, cost: 0 };
  expect(recommend([dominated, ...plans], 'cost')).toBe(plans[0]);
  expect(recommend(plans, 'balanced')).toBe(plans[1]);
  expect(recommend(plans, 'hours')).toBe(plans[2]);
  expect(recommend(plans, 'co2')).toBe(plans[0]);
  expect(recommend([plans[2]], 'balanced')).toBe(plans[2]);
  expect(recommend([], 'balanced')).toBeNull();
});

it('changes priority, inspects points and switches the vertical axis', async () => {
  const user = userEvent.setup();
  render(<AppProvider><FleetTradeoffs plans={plans} /></AppProvider>);
  expect(screen.getByLabelText('Inspect plan')).toHaveValue('1');
  await user.selectOptions(screen.getByLabelText('Recommendation priority'), 'fuel');
  expect(screen.getByLabelText('Inspect plan')).toHaveValue('0');
  await user.click(screen.getByRole('button', { name: /Inspect plan 3/ }));
  expect(screen.getByLabelText('Inspect plan')).toHaveValue('2');
  expect(screen.getByText('-4 vs recommended')).toBeInTheDocument();
  await user.selectOptions(screen.getByLabelText('Vertical axis'), 'cost');
  expect(screen.getByLabelText('Vertical axis')).toHaveValue('cost');
});
