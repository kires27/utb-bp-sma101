import { describe, expect, it } from 'vitest';
import { isNumber, isRealNumber, roundAnyNumber } from '#shared/functions/numeric';

describe('roundAnyNumber', () => {
	it('abbreviates large values', () => {
		expect(roundAnyNumber(1_234_000_000)).toBe('1.2 B');
		expect(roundAnyNumber(2_400_000)).toBe('2.4 M');
		expect(roundAnyNumber(1_500_000_000_000)).toBe('1.5 T');
		expect(roundAnyNumber(-1_000_000_000_000)).toBe('-1 T');
	});

	it('rounds small values to the requested decimals', () => {
		expect(roundAnyNumber(123.4567, 2)).toBe(123.46);
		expect(roundAnyNumber(123.4, 0)).toBe(123);
	});

	it('returns null for invalid input', () => {
		expect(roundAnyNumber(NaN)).toBeNull();
		expect(roundAnyNumber('12')).toBeNull();
		expect(roundAnyNumber(1.234, 1.5)).toBeNull();
	});
});

describe('number guards', () => {
	it('isNumber accepts only real numbers', () => {
		expect(isNumber(5)).toBe(true);
		expect(isNumber(NaN)).toBe(false);
		expect(isNumber('5')).toBe(false);
	});

	it('isRealNumber accepts only safe positive integers', () => {
		expect(isRealNumber(5)).toBe(true);
		expect(isRealNumber(0)).toBe(false);
		expect(isRealNumber(-1)).toBe(false);
		expect(isRealNumber(5.5)).toBe(false);
	});
});
