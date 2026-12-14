import { describe, expect, it } from 'vitest';
import { getMarketStatus } from '~/utils/marketStatus';

const NYSE = {
	timezone: 'America/New_York',
	open_time: '09:30',
	close_time: '16:00',
	week_pattern: '1111100',
};

const at = (iso) => new Date(iso);
const utc = (status) => new Date(status.nextEvent.utcMs).toISOString();

describe('getMarketStatus', () => {
	it('reports open during the regular session, next event is close', () => {
		const status = getMarketStatus(NYSE, at('2026-06-15T14:00:00Z')); // 10:00 EDT

		expect(status.isOpen).toBe(true);
		expect(status.nextEvent.type).toBe('closes');
		expect(utc(status)).toBe('2026-06-15T20:00:00.000Z');
	});

	it('reports closed before open and points at the same-day open', () => {
		const status = getMarketStatus(NYSE, at('2026-06-15T12:00:00Z')); // 08:00 EDT

		expect(status.isOpen).toBe(false);
		expect(status.nextEvent.type).toBe('opens');
		expect(utc(status)).toBe('2026-06-15T13:30:00.000Z');
	});

	it('uses the standard-time offset in winter', () => {
		const status = getMarketStatus(NYSE, at('2026-01-12T15:00:00Z')); // 10:00 EST

		expect(status.isOpen).toBe(true);
		expect(utc(status)).toBe('2026-01-12T21:00:00.000Z');
	});

	it('rolls a weekend close to the Monday open', () => {
		const status = getMarketStatus(NYSE, at('2026-06-20T15:00:00Z')); // Saturday

		expect(status.isOpen).toBe(false);
		expect(utc(status)).toBe('2026-06-22T13:30:00.000Z');
	});

	it('treats the lunch break as closed with a re-open event', () => {
		const JPX = {
			timezone: 'Asia/Tokyo',
			open_time: '09:00',
			close_time: '15:00',
			break_start_time: '11:30',
			break_end_time: '12:30',
			week_pattern: '1111100',
		};
		const status = getMarketStatus(JPX, at('2026-06-15T02:45:00Z')); // 11:45 JST

		expect(status.isOpen).toBe(false);
		expect(status.nextEvent.type).toBe('opens');
		expect(utc(status)).toBe('2026-06-15T03:30:00.000Z');
	});

	it('returns null for unusable exchange info', () => {
		expect(getMarketStatus(null)).toBeNull();
		expect(
			getMarketStatus({
				timezone: 'UTC',
				open_time: 'garbage',
				close_time: '16:00',
			}),
		).toBeNull();
	});
});
