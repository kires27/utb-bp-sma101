export const features = [
	{
		accentColor: "teal",
		titleKey: "home.features.financialAnalysis.title",
		descriptionKey: "home.features.financialAnalysis.description",
	},
	{
		accentColor: "purple",
		titleKey: "home.features.intrinsicValue.title",
		descriptionKey: "home.features.intrinsicValue.description",
	},
	{
		accentColor: "gold",
		titleKey: "page.stockProfile",
		descriptionKey: "home.features.companyProfile.description",
	},
	{
		accentColor: "blue",
		titleKey: "home.features.smartWatchlist.title",
		descriptionKey: "home.features.smartWatchlist.description",
	}
];

export const floatCards = [
	{
		symbol: "AAPL",
		value: "+2.41%",
		up: true,
		dot: "var(--teal)",
		className: "float--1",
	},
	{
		symbol: "S&P 500",
		value: "5,234",
		up: true,
		dot: "var(--blue)",
		className: "float--2",
	},
	{
		symbol: "Portfolio",
		value: "+12.4k",
		up: true,
		dot: "var(--gold)",
		className: "float--3",
	},
	{
		symbol: "VIX",
		value: "13.42",
		up: false,
		dot: "var(--rose)",
		className: "float--4",
	},
];

export const plans = [
	{
		nameKey: "home.pricing.plans.free.name",
		price: "€0",
		periodKey: "home.pricing.perMonth",
		descriptionKey: "home.pricing.plans.free.description",
		features: [
		],
		popular: false,
		buttonTextKey: "home.pricing.plans.free.cta",
	},
	{
		nameKey: "home.pricing.plans.starter.name",
		price: "€5",
		periodKey: "home.pricing.perMonth",
		descriptionKey: "home.pricing.plans.starter.description",
		features: [
		],
		popular: false,
		buttonTextKey: "home.pricing.plans.starter.cta",
	},
	{
		nameKey: "home.pricing.plans.pro.name",
		price: "€15",
		periodKey: "home.pricing.perMonth",
		descriptionKey: "home.pricing.plans.pro.description",
		features: [
		],
		popular: true,
		buttonTextKey: "home.pricing.plans.pro.cta",
	},
	{
		nameKey: "home.pricing.plans.premium.name",
		price: "€30",
		periodKey: "home.pricing.perMonth",
		descriptionKey: "home.pricing.plans.premium.description",
		features: [
		],
		popular: false,
		buttonTextKey: "home.pricing.plans.premium.cta",
	},
];
