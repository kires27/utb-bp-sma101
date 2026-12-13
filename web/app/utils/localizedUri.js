import { URI } from "#shared/constants/routes"

/**
 * Return a locale-prefixed copy of the `URI` route constants.
 * Strings become localized paths, functions are wrapped and localized
 * on call. `API` paths are never localized (server endpoints).
 */
export function useLocalizedUri() {
	const localePath = useLocalePath()

	const wrap = (value) =>
		typeof value === "function"
			? (...args) => localePath(value(...args))
			: localePath(value)

	const map = (node) =>
		Object.fromEntries(
			Object.entries(node).map(([key, value]) => [
				key,
				value && typeof value === "object" ? map(value) : wrap(value),
			]),
		)

	return map(URI)
}
