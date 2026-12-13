<script setup>
import { plans, features } from "~/features/homepage/constants/homepage"
import CardPricing from "~/features/homepage/components/CardPricing.vue";
import HeroSection from "~/features/homepage/components/HeroSection.vue";

const { t } = useI18n();

const featureCards = computed(() =>
	features.map((feature) => ({
		accentColor: feature.accentColor,
		title: t(feature.titleKey),
		description: t(feature.descriptionKey),
	})),
);

const planCards = computed(() =>
	plans.map((plan) => ({
		name: t(plan.nameKey),
		price: plan.price,
		period: t(plan.periodKey),
		description: t(plan.descriptionKey),
		features: plan.features,
		popular: plan.popular,
		buttonText: t(plan.buttonTextKey),
	})),
);
</script>

<template>

	<Container gap="lg">
		<HeroSection />

		<Section id="features" width="lg">
			<SectionHeader :label="t('home.features.label')">
				{{ t("home.features.title") }}
				<strong>{{ t("home.features.titleStrong") }}</strong>
			</SectionHeader>

			<Grid :cols="4" >
				<CardBasic v-for="feature in featureCards" :key="feature.title" v-bind="feature" />
			</Grid>
		</Section>
		
		<Section id="pricing" width="lg">
			<SectionHeader :label="t('home.pricing.label')">
				{{ t("home.pricing.title") }}
				<strong>{{ t("home.pricing.titleStrong") }}</strong>
			</SectionHeader>

			<Grid :cols="4" >
				<CardPricing v-for="plan in planCards" :key="plan.name" v-bind="plan">
					<template #actions>
						<Button :variant="plan.popular ? 'primary' : 'secondary'" wide>
							{{ plan.buttonText }}
						</Button>
					</template>
				</CardPricing>
			</Grid>
		</Section>
	</Container>

	<Footer />
</template>

<style scoped>
#pricing {
	margin-bottom: 5rem;
}
</style>
