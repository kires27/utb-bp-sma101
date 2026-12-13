export default defineI18nConfig(() => ({
	fallbackWarn: false,
	missingWarn: false,
	numberFormats: {
		en: {
			decimal: {
				style: "decimal",
				maximumFractionDigits: 2,
			},
			currency: {
				style: "currency",
				currency: "USD",
			},
			percent: {
				style: "percent",
				minimumFractionDigits: 1,
				maximumFractionDigits: 2,
			},
		},
		cs: {
			decimal: {
				style: "decimal",
				maximumFractionDigits: 2,
			},
			currency: {
				style: "currency",
				currency: "USD",
			},
			percent: {
				style: "percent",
				minimumFractionDigits: 1,
				maximumFractionDigits: 2,
			},
		},
	},
	datetimeFormats: {
		en: {
			short: {
				year: "numeric",
				month: "2-digit",
				day: "2-digit",
			},
			long: {
				year: "numeric",
				month: "long",
				day: "numeric",
			},
		},
		cs: {
			short: {
				year: "numeric",
				month: "2-digit",
				day: "2-digit",
			},
			long: {
				year: "numeric",
				month: "long",
				day: "numeric",
			},
		},
	},
}));
