import { expect, it } from 'vitest';
import { estimateVoyage } from '../modules/FuelExperiments';
import type { Vessel, Voyage } from '../types/fleet';

const vessel = { id: 'ship', baseFuelRateKgPerHour: 900, auxFuelRateKgPerHour: 60 } as Vessel;
const voyage = {
  vesselId: 'ship',
  segments: [
    { distanceNm: 70, plannedSpeedKnots: 14 },
    { distanceNm: 50, plannedSpeedKnots: 10 },
  ],
} as Voyage;

it('sums travel time across segments and includes auxiliary fuel', () => {
  expect(estimateVoyage(voyage, vessel)).toEqual({ hours: 10, kg: 9600 });
});

it('rejects missing segments, zero speed and a different vessel', () => {
  expect(estimateVoyage({ ...voyage, segments: [] }, vessel)).toBeNull();
  const stopped = { ...voyage.segments[0], plannedSpeedKnots: 0 };
  expect(estimateVoyage({ ...voyage, segments: [stopped] }, vessel)).toBeNull();
  expect(estimateVoyage({ ...voyage, vesselId: null }, vessel)).toBeNull();
});
