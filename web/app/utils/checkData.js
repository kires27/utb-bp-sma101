
/**
 * Check that every object has at least one key.
 * @param {...object} data
 * @returns {boolean}
 */
export function validateObjects(...data) {
	return data.every((obj) => (
		obj !== undefined &&
		obj !== null &&
		Object.keys(obj).length > 0
	));
}

/**
 * Check if value is within constraints.
 * 
 * @param {number} value
 * @param {[number | null, number | null]} cons constraints
 * @returns {number} return scale of difference from 1 to 3
 */
export function checkConstraints(value, cons) {
	let [min, max] = cons;
	
	if (min === null) min = value
	if (max === null) max = value

	if (typeof min !== 'number' || typeof max !== 'number')
        throw new Error("Constraints must be numbers.");

    if (value >= min && value <= max) return 1;
	
	return 3;
}