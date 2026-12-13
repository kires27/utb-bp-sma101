<script setup>
const { t } = useI18n()

useHead({
	title: () => t("page.about"),
})

definePageMeta({
	options: {
		footerFullSize: true,
	},
})

const pillars = [
	{ num: "01", key: "legal.about.framework.pillar1" },
	{ num: "02", key: "legal.about.framework.pillar2" },
	{ num: "03", key: "legal.about.framework.pillar3" },
	{ num: "04", key: "legal.about.framework.pillar4" },
]

const statItems = [
	{ num: "", key: "legal.about.stat1" },
	{ num: "", key: "legal.about.stat2" },
	{ num: "", key: "legal.about.stat3" },
]
</script>

<template>
	<Container gap="lg">
		<Section id="about" width="lg", top-margin="md">
			<Grid :cols="2" gap="lg" :bordered="false">
				<div class="about-text">
					<SectionHeader :label="t('legal.about.label')">
						<i18n-t
							keypath="legal.about.title"
							tag="span">
							<template #b1>
								<strong>{{ t("legal.about.titleStrong") }}</strong>
							</template>
						</i18n-t>
					</SectionHeader>

					<Text variant="body">
						<i18n-t
							keypath="legal.about.intro.p1"
							tag="span">
							<template #b1>
								<strong>{{ t("legal.about.intro.p1Strong") }}</strong>
							</template>
						</i18n-t>
					</Text>

					<Text variant="body">
						<i18n-t
							keypath="legal.about.intro.p2"
							tag="span">
							<template #b1>
								<strong>{{ t("legal.about.intro.p2Strong1") }}</strong>
							</template>
							<template #b2>
								<strong>{{ t("legal.about.intro.p2Strong2") }}</strong>
							</template>
						</i18n-t>
					</Text>

					<Text variant="body">
						{{ t("legal.about.intro.p3") }}
					</Text>

					<PullQuote :author="t('legal.about.quoteAuthor')">
						{{ t("legal.about.quote") }}
					</PullQuote>
				</div>
				<Grid :cols="1" gap="sm" alignContent="start">
					<CardBasic
						v-for="stat in statItems"
						:key="stat.key"
						:num="stat.num"
						:title="t(`${stat.key}.title`)"
						:description="t(`${stat.key}.desc`)" />
				</Grid>
			</Grid>
		</Section>

		<Section id="mission" width="lg">
			<SectionHeader :label="t('legal.about.mission.label')">
				{{ t("legal.about.mission.title") }}
			</SectionHeader>

			<Text variant="body">
				{{ t("legal.about.mission.body") }}
			</Text>

			<PullQuote :author="t('legal.about.quoteAuthor')">
				{{ t("legal.about.mission.quote") }}
			</PullQuote>
		</Section>

		<Section id="framework" width="lg">
			<SectionHeader :label="t('legal.about.framework.label')">
				{{ t("legal.about.framework.title") }}
			</SectionHeader>

			<Grid :cols="1">
				<CardBasic
					v-for="entry in pillars"
					:key="entry.key"
					:num="entry.num"
					:title="t(`${entry.key}.title`)"
					:description="t(`${entry.key}.desc`)" />
			</Grid>
		</Section>

		<Section id="methodology" width="lg">
			<SectionHeader
				:label="t('legal.about.methodology.label')">
				{{ t("legal.about.methodology.title") }}
			</SectionHeader>

			<Text variant="body">
				{{ t("legal.about.methodology.body1") }}
			</Text>
			<br />
			<Text variant="body">
				{{ t("legal.about.methodology.body2") }}
			</Text>
		</Section>

		<Section id="note" width="lg" bottom-margin="md">
			<SectionHeader :label="t('legal.about.note.label')">
				{{ t("legal.about.note.title") }}
			</SectionHeader>

			<Text variant="body">
				{{ t("legal.about.note.body") }}
			</Text>
		</Section>
	</Container>
	<Footer></Footer>
</template>

<style scoped>
.about-text>* {
	margin-bottom: 1.25rem;
}
</style>
