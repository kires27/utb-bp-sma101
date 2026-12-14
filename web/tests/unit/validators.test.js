import { describe, expect, it } from 'vitest';
import { validateIntrinsicValueInputs } from '#shared/validators/intrinsic-value';

const VALID = {
	growthDiscount: 10,
	cashFlowDiscount: 50,
	safetyMargin: 25,
	projectionHorizon: 5,
};

describe('validateIntrinsicValueInputs', () => {
	it('accepts a valid payload and returns the sanitized values', () => {
		const result = validateIntrinsicValueInputs(VALID);

		expect(result.valid).toBe(true);
		expect(result.errors).toEqual({});
		expect(result.value).toEqual(VALID);
	});

	it('rejects out-of-range discounts and margins', () => {
		const result = validateIntrinsicValueInputs({
			...VALID,
			growthDiscount: 101,
			safetyMargin: -1,
		});

		expect(result.valid).toBe(false);
		expect(result.errors.growthDiscount).toBeDefined();
		expect(result.errors.safetyMargin).toBeDefined();
	});

	it('rejects a projection horizon outside 3-10 or non-integer', () => {
		expect(
			validateIntrinsicValueInputs({ ...VALID, projectionHorizon: 2 }).valid,
		).toBe(false);
		expect(
			validateIntrinsicValueInputs({ ...VALID, projectionHorizon: 11 }).valid,
		).toBe(false);
		expect(
			validateIntrinsicValueInputs({ ...VALID, projectionHorizon: 5.5 }).valid,
		).toBe(false);
		expect(
			validateIntrinsicValueInputs({ ...VALID, projectionHorizon: 10 }).valid,
		).toBe(true);
	});

	it('rejects numbers smuggled in as "+"-prefixed strings', () => {
		const result = validateIntrinsicValueInputs({
			...VALID,
			cashFlowDiscount: '+50',
		});

		expect(result.valid).toBe(false);
		expect(result.errors.cashFlowDiscount).toBeDefined();
	});
});
