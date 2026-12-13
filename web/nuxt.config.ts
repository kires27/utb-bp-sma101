// https://nuxt.com/docs/api/configuration/nuxt-config
import { readdirSync } from "node:fs";

// Locale messages are split per area: `i18n/locales/<code>/<area>.json`.
// Read them from disk so adding an area never touches this config.
const localeFiles = (code) =>
	readdirSync(new URL(`./i18n/locales/${code}/`, import.meta.url))
		.filter((file) => file.endsWith(".json"))
		.sort()
		.map((file) => `${code}/${file}`);

export default defineNuxtConfig({
	compatibilityDate: "2025-07-15",
	devtools: { enabled: true },
	modules: [
		"@nuxt/eslint",
		"@nuxt/icon",
		"@nuxt/image",
		"@nuxtjs/supabase",
		"@nuxtjs/i18n",
		"@nuxtjs/sitemap",
	],
	site: {
		url: process.env.NUXT_PUBLIC_SITE_URL || "https://sma101.netlify.app",
		name: "MEIC",
	},
	sitemap: {
		exclude: ["/watchlist", "/user/**", "/auth/**"],
	},
	i18n: {
		defaultLocale: "en",
		strategy: "prefix_except_default",
		baseUrl: process.env.NUXT_PUBLIC_SITE_URL || "https://sma101.netlify.app",
		locales: [
			{
				code: "en",
				language: "en-US",
				name: "English",
				files: localeFiles("en"),
			},
			{
				code: "cs",
				language: "cs-CZ",
				name: "Čeština",
				files: localeFiles("cs"),
			},
		],
		lazy: true,
		detectBrowserLanguage: {
			useCookie: true,
			cookieKey: "i18n_locale",
			redirectOn: "root",
			fallbackLocale: "en",
		},
	},
	app: {
		head: {
			titleTemplate: "%s | MEIC",
		},
	},
	eslint: {},
	runtimeConfig: {
		supabaseUrl: process.env.SUPABASE_URL,
		supabaseKey: process.env.SUPABASE_KEY,
		supabaseSecretKey: process.env.SUPABASE_SECRET_KEY,
		public: {},
	},
	supabase: {
		redirect: false,
		url: process.env.SUPABASE_URL,
		key: process.env.SUPABASE_KEY,
	},
	components: [
		{ path: "~/ui", pathPrefix: false },
	],
	css: [
		"~/styles/app.css",
	],
	typescript: {
		nodeTsConfig: {
			compilerOptions: {
				types: ["node"],
			},
		},
	},
	alias: {}
});
