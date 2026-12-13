<script setup>
const { t } = useI18n()

useHead(() => ({ title: t("page.privacy") }))

definePageMeta({
	options: {
		footerFullSize: true,
	},
})
</script>

<template>
	<Container>
		<Section id="intro" width="lg" topMargin="sm" bottomMargin="sm">
			<SectionHeader :label="t('legal.privacy.label')">
				{{ t("legal.privacy.title") }}
			</SectionHeader>

			<Text variant="body-sm" tone="muted">
				{{ t("legal.privacy.updated") }}
			</Text>

			<br />

			<Text variant="body">
				{{ t("legal.privacy.intro") }}
			</Text>
		</Section>

		<Section id="information" width="lg" topMargin="sm" bottomMargin="sm">
			<SectionHeader
				:label="t('legal.privacy.collection.label')">
				{{ t("legal.privacy.collection.title") }}
			</SectionHeader>

			<Text variant="body">
				<i18n-t
					keypath="legal.privacy.collection.account.body"
					tag="span">
					<template #b1>
						<strong>
							{{ t("legal.privacy.collection.account.label") }}
						</strong>
					</template>
				</i18n-t>
			</Text>

			<Text variant="body">
				<i18n-t
					keypath="legal.privacy.collection.usage.body"
					tag="span">
					<template #b1>
						<strong>
							{{ t("legal.privacy.collection.usage.label") }}
						</strong>
					</template>
				</i18n-t>
			</Text>

			<Text variant="body">
				<i18n-t
					keypath="legal.privacy.collection.cookies.body"
					tag="span">
					<template #b1>
						<strong>
							{{ t("legal.privacy.collection.cookies.label") }}
						</strong>
					</template>
				</i18n-t>
			</Text>
		</Section>

		<Section id="use" width="lg" topMargin="sm" bottomMargin="sm">
			<SectionHeader :label="t('legal.privacy.use.label')">
				{{ t("legal.privacy.use.title") }}
			</SectionHeader>

			<Text variant="body">
				{{ t("legal.privacy.use.body1") }}
			</Text>

			<Text variant="body">
				{{ t("legal.privacy.use.body2") }}
			</Text>
		</Section>

		<Section id="sharing" width="lg" topMargin="sm" bottomMargin="sm">
			<SectionHeader :label="t('legal.privacy.sharing.label')">
				{{ t("legal.privacy.sharing.title") }}
			</SectionHeader>

			<Text variant="body">
				{{ t("legal.privacy.sharing.body1") }}
			</Text>

			<Text variant="body">
				{{ t("legal.privacy.sharing.body2") }}
			</Text>
		</Section>

		<Section id="security" width="lg" topMargin="sm" bottomMargin="sm">
			<SectionHeader :label="t('legal.privacy.security.label')">
				{{ t("legal.privacy.security.title") }}
			</SectionHeader>

			<Text variant="body">
				{{ t("legal.privacy.security.body") }}
			</Text>
		</Section>

		<Section id="rights" width="lg" topMargin="sm" bottomMargin="sm">
			<SectionHeader :label="t('legal.privacy.rights.label')">
				{{ t("legal.privacy.rights.title") }}
			</SectionHeader>

			<Text variant="body">
				{{ t("legal.privacy.rights.body1") }}
			</Text>

			<Text variant="body">
				{{ t("legal.privacy.rights.body2") }}
			</Text>
		</Section>

		<Section id="contact" width="lg" topMargin="sm" bottomMargin="sm">
			<SectionHeader :label="t('legal.privacy.contact.label')">
				{{ t("legal.privacy.contact.title") }}
			</SectionHeader>

			<Text variant="body">
				<i18n-t
					keypath="legal.privacy.contact.body"
					tag="span">
					<template #email>
						<strong>privacy@meic.com</strong>
					</template>
				</i18n-t>
			</Text>
		</Section>
	</Container>
	<Footer />
</template>
