<script setup>
const { t } = useI18n()

useHead(() => ({ title: t("page.disclaimer") }))

definePageMeta({
	options: {
		footerFullSize: true,
	},
})
</script>

<template>
	<Container>
		<Section id="intro" width="lg" topMargin="sm" bottomMargin="sm">
			<SectionHeader :label="t('legal.disclaimer.label')">
				{{ t("legal.disclaimer.title") }}
			</SectionHeader>

			<Text variant="body-sm" tone="muted">
				{{ t("legal.disclaimer.updated") }}
			</Text>

			<br />

			<Text variant="body">
				{{ t("legal.disclaimer.intro") }}
			</Text>
		</Section>

		<Section id="advice" width="lg" topMargin="sm" bottomMargin="sm">
			<SectionHeader
				:label="t('legal.disclaimer.advice.label')">
				{{ t("legal.disclaimer.advice.title") }}
			</SectionHeader>

			<Text variant="body">
				{{ t("legal.disclaimer.advice.body1") }}
			</Text>

			<Text variant="body">
				{{ t("legal.disclaimer.advice.body2") }}
			</Text>
		</Section>

		<Section id="accuracy" width="lg" topMargin="sm" bottomMargin="sm">
			<SectionHeader
				:label="t('legal.disclaimer.accuracy.label')">
				{{ t("legal.disclaimer.accuracy.title") }}
			</SectionHeader>

			<Text variant="body">
				{{ t("legal.disclaimer.accuracy.body1") }}
			</Text>

			<Text variant="body">
				{{ t("legal.disclaimer.accuracy.body2") }}
			</Text>
		</Section>

		<Section id="liability" width="lg" topMargin="sm" bottomMargin="sm">
			<SectionHeader
				:label="t('legal.disclaimer.liability.label')">
				{{ t("legal.disclaimer.liability.title") }}
			</SectionHeader>

			<Text variant="body">
				{{ t("legal.disclaimer.liability.body1") }}
			</Text>

			<Text variant="body">
				{{ t("legal.disclaimer.liability.body2") }}
			</Text>
		</Section>

		<Section id="external" width="lg" topMargin="sm" bottomMargin="sm">
			<SectionHeader
				:label="t('legal.disclaimer.external.label')">
				{{ t("legal.disclaimer.external.title") }}
			</SectionHeader>

			<Text variant="body">
				{{ t("legal.disclaimer.external.body") }}
			</Text>
		</Section>

		<Section id="changes" width="lg" topMargin="sm" bottomMargin="sm">
			<SectionHeader
				:label="t('legal.disclaimer.changes.label')">
				{{ t("legal.disclaimer.changes.title") }}
			</SectionHeader>

			<Text variant="body">
				{{ t("legal.disclaimer.changes.body") }}
			</Text>
		</Section>

		<Section id="contact" width="lg" topMargin="sm" bottomMargin="sm">
			<SectionHeader
				:label="t('legal.disclaimer.contact.label')">
				{{ t("legal.disclaimer.contact.title") }}
			</SectionHeader>

			<Text variant="body">
				<i18n-t
					keypath="legal.disclaimer.contact.body"
					tag="span">
					<template #email>
						<strong>legal@meic.com</strong>
					</template>
				</i18n-t>
			</Text>
		</Section>
	</Container>
	<Footer />
</template>
