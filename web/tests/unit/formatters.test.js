import { describe, expect, it } from 'vitest';
import {
	formatPrice,
	snakeCaseToNormal,
	styleMedianSignal,
} from '#shared/functions/formatters';
import { formatDateOnly } from '~/utils/formatData';

describe('styleMedianSignal', () => {
	it('marks values within 5% of the median as close', () => {
		expect(styleMedianSignal(104, 100, true)).toBe('val-close');
	});

	it('uses the metric direction to pick pos/neg', () => {
		expect(styleMedianSignal(110, 100, true)).toBe('val-pos');
		expect(styleMedianSignal(90, 100, true)).toBe('val-neg');
		// lower is better (e.g. debt_to_equity)
		expect(styleMedianSignal(110, 100, false)).toBe('val-neg');
		expect(styleMedianSignal(90, 100, false)).toBe('val-pos');
	});

	it('is empty when a value or median is missing/zero', () => {
		expect(styleMedianSignal(null, 100, true)).toBe('val-empty');
		expect(styleMedianSignal(100, null, true)).toBe('val-empty');
		expect(styleMedianSignal(100, 0, true)).toBe('val-empty');
	});
});

describe('formatPrice', () => {
	it('formats a USD price for the locale', () => {
		expect(formatPrice(1234.5, 'en-US')).toBe('$1,234.50');
	});

	it('renders a placeholder for missing prices', () => {
		expect(formatPrice(null)).toContain('f-na');
	});
});

describe('snakeCaseToNormal', () => {
	it('keeps the ratio abbreviations and title-cases the rest', () => {
		expect(snakeCaseToNormal('pb_ratio')).toBe('PB Ratio');
		expect(snakeCaseToNormal('gross_margin')).toBe('Gross Margin');
	});
});

describe('formatDateOnly', () => {
	it('formats a date-only string without timezone shifting', () => {
		expect(formatDateOnly('2026-09-30', 'en-US')).toBe('Sep 30, 2026');
	});

	it('localizes to cs', () => {
		expect(formatDateOnly('2026-09-30', 'cs-CZ')).toBe('30. 9. 2026');
	});

	it('returns "" for missing or malformed input', () => {
		expect(formatDateOnly(null, 'en-US')).toBe('');
		expect(formatDateOnly('', 'en-US')).toBe('');
		expect(formatDateOnly('garbage', 'en-US')).toBe('');
	});
});
