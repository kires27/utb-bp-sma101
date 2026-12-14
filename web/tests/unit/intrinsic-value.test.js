import { describe, expect, it } from 'vitest';
import calculateIntrinsicValue from '~~/server/calculations/intrinsicValue';

const fy = (fiscal_date, free_cash_flow) => ({ fiscal_date, free_cash_flow });

// newest first, 5 years
const CASH_FLOW = [
	fy('2024-12-31', 120),
	fy('2023-12-31', 100),
	fy('2022-12-31', 90),
	fy('2021-12-31', 80),
	fy('2020-12-31', 70),
];

// peer P/FCF 15, price 50, cash 200, 100 shares, growth discount 10%,
// future discount 50%, margin of safety 25%, 5y projection
function run(cashFlow = CASH_FLOW) {
	return calculateIntrinsicValue(15, 50, 200, 100, cashFlow, 10, 50, 25, 5);
}

function catchError(fn) {
	try {
		fn();
	} catch (err) {
		return err;
	}
	return null;
}

describe('calculateIntrinsicValue (DCF)', () => {
	it('matches the golden DCF result', () => {
		const result = run();

		expect(result.projection_horizon).toBe(5);
		expect(result.agr_years).toBe(4);
		expect(result.annual_growth_rate[0]).toBeCloseTo(14.425, 3);
		expect(result.intrinsic_value[0]).toBeCloseTo(814.7031, 4);
		expect(result.intrinsic_value_per_share[0]).toBeCloseTo(6.1103, 4);
		expect(result.iv_upside[0]).toBeCloseTo(-87.7795, 4);
		expect(result.iv_upside[1]).toBe('-87.8%');
	});

	it('throws 400 when fewer than 3 usable free cash flows', () => {
		const err = catchError(() => run(CASH_FLOW.slice(0, 2)));

		expect(err?.statusCode).toBe(400);
		expect(err?.message).toMatch(/Not enough free cash flow/);
	});

	it('throws 400 when statements are not newest-first', () => {
		const err = catchError(() => run([...CASH_FLOW].reverse()));

		expect(err?.statusCode).toBe(400);
		expect(err?.message).toMatch(/corrupted/);
	});

	it('falls back to near-zero growth when the FCF span is negative', () => {
		const result = run([
			fy('2024-12-31', 100),
			fy('2023-12-31', 50),
			fy('2022-12-31', -20),
			fy('2021-12-31', -40),
		]);

		// conservative 0.0001 growth rate, reported as percent
		expect(result.annual_growth_rate[0]).toBeCloseTo(0.01, 6);
	});
});
