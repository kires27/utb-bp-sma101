/**
 * Localized display labels for server-side values (sectors, FA groups,
 * metric columns). Unknown values fall back to the raw string so new DB
 * values stay readable instead of rendering a missing-key warning.
 */
export function useLabels() {
	const { t } = useI18n();
	const slug = (v) =>
		String(v)
			.toLowerCase()
			.replace(/[^a-z0-9]+/g, "_")
			.replace(/^_|_$/g, "");

	return {
		sector: (v) => (v ? t(`labels.sector.${slug(v)}`, v) : ""),
		group: (v) => (v ? t(`labels.group.${slug(v)}`, v) : ""),
		metric: (v) => (v ? t(`labels.metric.${slug(v)}`, v) : ""),
	};
}
