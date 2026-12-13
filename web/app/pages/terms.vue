<script setup>
const { t } = useI18n()

useHead(() => ({ title: t("page.terms") }))

definePageMeta({
	options: {
		footerFullSize: true,
	},
})
</script>

<template>
	<Container>
		<Section id="intro" width="lg" topMargin="sm" bottomMargin="sm">
			<SectionHeader :label="t('legal.terms.label')">
				{{ t("legal.terms.title") }}
			</SectionHeader>

			<Text variant="body-sm" tone="muted">
				{{ t("legal.terms.updated") }}
			</Text>

			<br />

			<Text variant="body">
				{{ t("legal.terms.intro") }}
			</Text>
		</Section>

		<Section id="account" width="lg" topMargin="sm" bottomMargin="sm">
			<SectionHeader :label="t('legal.terms.account.label')">
				{{ t("legal.terms.account.title") }}
			</SectionHeader>

			<Text variant="body">
				{{ t("legal.terms.account.body1") }}
			</Text>

			<Text variant="body">
				{{ t("legal.terms.account.body2") }}
			</Text>
		</Section>

		<Section id="use" width="lg" topMargin="sm" bottomMargin="sm">
			<SectionHeader
				:label="t('legal.terms.acceptableUse.label')">
				{{ t("legal.terms.acceptableUse.title") }}
			</SectionHeader>

			<Text variant="body">
				{{ t("legal.terms.acceptableUse.body1") }}
			</Text>

			<Text variant="body">
				{{ t("legal.terms.acceptableUse.body2") }}
			</Text>
		</Section>

		<Section id="disclaimer" width="lg" topMargin="sm" bottomMargin="sm">
			<SectionHeader :label="t('legal.terms.advice.label')">
				{{ t("legal.terms.advice.title") }}
			</SectionHeader>

			<Text variant="body">
				{{ t("legal.terms.advice.body1") }}
			</Text>

			<Text variant="body">
				{{ t("legal.terms.advice.body2") }}
			</Text>
		</Section>

		<Section id="subscription" width="lg" topMargin="sm" bottomMargin="sm">
			<SectionHeader
				:label="t('legal.terms.subscription.label')">
				{{ t("legal.terms.subscription.title") }}
			</SectionHeader>

			<Text variant="body">
				{{ t("legal.terms.subscription.body1") }}
			</Text>

			<Text variant="body">
				{{ t("legal.terms.subscription.body2") }}
			</Text>
		</Section>

		<Section id="termination" width="lg" topMargin="sm" bottomMargin="sm">
			<SectionHeader
				:label="t('legal.terms.termination.label')">
				{{ t("legal.terms.termination.title") }}
			</SectionHeader>

			<Text variant="body">
				{{ t("legal.terms.termination.body1") }}
			</Text>

			<Text variant="body">
				{{ t("legal.terms.termination.body2") }}
			</Text>
		</Section>

		<Section id="liability" width="lg" topMargin="sm" bottomMargin="sm">
			<SectionHeader :label="t('legal.terms.liability.label')">
				{{ t("legal.terms.liability.title") }}
			</SectionHeader>

			<Text variant="body">
				{{ t("legal.terms.liability.body") }}
			</Text>
		</Section>

		<Section id="contact" width="lg" topMargin="sm" bottomMargin="sm">
			<SectionHeader :label="t('legal.terms.contact.label')">
				{{ t("legal.terms.contact.title") }}
			</SectionHeader>

			<Text variant="body">
				<i18n-t keypath="legal.terms.contact.body" tag="span">
					<template #email>
						<strong>legal@meic.com</strong>
					</template>
				</i18n-t>
			</Text>
		</Section>
	</Container>
	<Footer />
</template>
