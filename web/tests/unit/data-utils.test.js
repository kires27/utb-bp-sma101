import { describe, expect, it } from 'vitest';
import { decodeData } from '~/utils/formatData';
import { checkConstraints, validateObjects } from '~/utils/checkData';

describe('decodeData', () => {
	it('decodes ints and floats', () => {
		expect(decodeData('42')).toBe(42);
		expect(decodeData('1.5')).toBe(1.5);
		expect(decodeData(' -3.5 ')).toBe(-3.5);
	});

	it('returns null for non-numeric or empty input', () => {
		expect(decodeData('abc')).toBeNull();
		expect(decodeData('')).toBeNull();
		expect(decodeData(null)).toBeNull();
		expect(decodeData(undefined)).toBeNull();
	});
});

describe('validateObjects', () => {
	it('is true only when every object has keys', () => {
		expect(validateObjects()).toBe(true);
		expect(validateObjects({ a: 1 }, { b: 2 })).toBe(true);
		expect(validateObjects({ a: 1 }, {})).toBe(false);
		expect(validateObjects({ a: 1 }, undefined)).toBe(false);
		expect(validateObjects({ a: 1 }, null)).toBe(false);
	});
});

describe('checkConstraints', () => {
	it('returns 1 inside the range and 3 outside', () => {
		expect(checkConstraints(5, [0, 10])).toBe(1);
		expect(checkConstraints(11, [0, 10])).toBe(3);
		expect(checkConstraints(-1, [0, 10])).toBe(3);
	});

	it('treats null bounds as unbounded', () => {
		expect(checkConstraints(100, [null, 10])).toBe(3);
		expect(checkConstraints(-100, [0, null])).toBe(3);
		expect(checkConstraints(5, [null, null])).toBe(1);
	});
});
