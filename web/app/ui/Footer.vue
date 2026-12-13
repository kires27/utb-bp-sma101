<script setup>
import logo from "~/assets/brand/logo.png"
import { useLocalizedUri } from "~/utils/localizedUri";

const { t } = useI18n();

const uri = useLocalizedUri();

defineProps({
	fullMode: {
		type: Boolean,
		default: true,
	},
})

const email = ref("")

const footerLinks = computed(() => ({
	product: [
		{ label: t("home.footer.links.listOfSymbols"), to: uri.listStocks },
		{ label: t("home.footer.links.features"), to: "/#features" },
		{ label: t("home.footer.links.pricing"), to: "/#pricing" },
		{ label: t("home.footer.links.roadmap"), to: "#" },
	],
	resources: [
		{ label: t("home.footer.links.helpCenter"), to: "#" },
		{ label: t("home.footer.links.tutorials"), to: "#" },
		{ label: t("home.footer.links.marketData"), to: "#" },
		{ label: t("home.footer.links.apiDocs"), to: "#" },
	],
	company: [
		{ label: t("home.footer.links.about"), to: uri.about },
		{ label: t("home.footer.links.blog"), to: "#" },
		{ label: t("home.footer.links.contact"), to: "#" },
		{ label: t("home.footer.links.support"), to: "#" },
	],
}))

const year = new Date().getFullYear();
</script>

<template>
	<div class="footer">
		<!-- <div v-if="fullMode"> -->
		<div v-if="false">
			<Section width="lg" topMargin="sm" bottomMargin="sm" class="footer-top">
				<div class="footer-col--brand">
					<Branding show="name" />

					<Text variant="body-sm" tone="muted" class="footer-desc">
						{{ t("home.footer.tagline") }}
					</Text>
					<div style="display: flex;">
						<Input v-model="email" type="email" placeholder="your@email.com" has-button>
						</Input>
						<Button size="md">
							<Icon name="material-symbols:search" />
						</Button>
					</div>
				</div>

				<div class="footer-col">
					<Text variant="label" class="footer-col-title">{{ t("home.footer.columns.product") }}</Text>
					<ul class="footer-links">
						<li v-for="link in footerLinks.product" :key="link.label">
							<NuxtLink :to="link.to">
								<Text variant="body-sm" tone="muted" link>{{ link.label }}</Text>
							</NuxtLink>
						</li>
					</ul>
				</div>

				<div class="footer-col">
					<Text variant="label" class="footer-col-title">{{ t("home.footer.columns.resources") }}</Text>
					<ul class="footer-links">
						<li v-for="link in footerLinks.resources" :key="link.label">
							<NuxtLink :to="link.to">
								<Text variant="body-sm" tone="muted" link>{{ link.label }}</Text>
							</NuxtLink>
						</li>
					</ul>
				</div>

				<div class="footer-col footer-col--last">
					<Text variant="label" class="footer-col-title">{{ t("home.footer.columns.company") }}</Text>
					<ul class="footer-links">
						<li v-for="link in footerLinks.company" :key="link.label">
							<NuxtLink :to="link.to">
								<Text variant="body-sm" tone="muted" link>{{ link.label }}</Text>
							</NuxtLink>
						</li>
					</ul>
				</div>
			</Section>
		</div>

		<Section class="footer-bottom">
			<Text variant="body-sm" tone="muted">{{ t("home.footer.copyright", { year }) }}</Text>
			<div class="footer-legal">
				<NuxtLink :to="uri.privacy">
					<Text variant="body-sm" tone="muted" link>{{ t("page.privacy") }}</Text>
				</NuxtLink>
				<NuxtLink :to="uri.terms">
					<Text variant="body-sm" tone="muted" link>{{ t("page.terms") }}</Text>
				</NuxtLink>
				<NuxtLink :to="uri.disclaimer">
					<Text variant="body-sm" tone="muted" link>{{ t("page.disclaimer") }}</Text>
				</NuxtLink>
			</div>
		</Section>
	</div>
</template>

<style scoped>
.footer {
	border-top: 1px solid var(--border);
	display: flex;
	flex-direction: column;
	align-items: center;
}

.footer-top {
	display: flex;
	justify-content: space-between;
}

.footer-col--brand {
	width: 300px;
}

.footer-col {
	width: 150px;
}


.footer-desc {
	margin-bottom: 1.25rem;
}

.footer-col-title {
	display: block;
	margin-bottom: 1.25rem;
}

.footer-links {
	display: flex;
	flex-direction: column;
	gap: 0.6rem;
}

.footer-bottom {
	border-top: 1px solid var(--border);
	padding: 1rem 3rem;
	display: flex;
	justify-content: space-between;
	align-items: center;
	width: 100%;
}

.footer-legal {
	display: flex;
	gap: 1.5rem;
}
</style>
