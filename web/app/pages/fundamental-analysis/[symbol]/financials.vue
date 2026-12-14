<script setup>
import { cached } from "~/utils/cache"
import { formatDateOnly } from "~/utils/formatData.js"
import { formatRelativeAge } from "~/utils/marketStatus"
import { snakeCaseToNormal } from "#shared/functions/formatters"
import { roundAnyNumber } from "#shared/functions/numeric"
import { styleMedianSignal } from "#shared/functions/formatters"
import { API } from "#shared/constants/routes"
import { useLabels } from "~/utils/labels"
import graph from "~/assets/placeholders/financials-graph.png"

const route = useRoute()
const symbol = computed(() =>
	(route.params.symbol || "").toString().toUpperCase(),
)

const { t, locale } = useI18n()
const labels = useLabels()

// FA group names arrive as raw server strings ("financial stability"),
// metric keys as snake_case column names. Both go through the label map
// first and fall back to the generic formatter when the map has no key.
function groupLabel(key) {
	const label = labels.group(key)
	return label === key ? snakeCaseToNormal(key) : label
}

function metricLabel(key) {
	const label = labels.metric(key)
	return label === key ? snakeCaseToNormal(key) : label
}

useHead(() => ({ title: `${symbol.value} - ${t("page.financials")}` }))

const analysis = ref(null)
const pending = ref(true)
const error = ref(null)

watch(symbol, async () => {
	pending.value = true
	error.value = null
	analysis.value = null

	try {
		analysis.value = await cached(
			`fa-financials-${symbol.value}`,
			() => $fetch(API.stocks.get_financials(symbol.value)),
		)
	} catch (e) {
		error.value = e
	} finally {
		pending.value = false
	}
}, { immediate: true })

// ---- FA freshness (client-only: SSR renders UTC, client local — mismatch) ----
const isHydrated = ref(false)
onMounted(() => { isHydrated.value = true })

// Relative age from the last FA compute ("3 days ago")
const updatedAge = computed(() => {
	if (!isHydrated.value) return ""
	const ts = analysis.value?.maintenance_update
	if (!ts) return ""
	const date = new Date(ts)
	if (Number.isNaN(date.getTime())) return ""
	return formatRelativeAge(date, locale.value)
})

// Statement period the analysis is anchored to (absolute date only)
const fiscalPeriod = computed(() => {
	const fiscal = analysis.value?.fiscal_date
	if (!fiscal) return ""
	const formatted = formatDateOnly(fiscal, locale.value)
	return formatted || fiscal
})

function formatMetricValue(key, raw) {
	if (raw === null || raw === undefined) return "Nan"
	if (analysis.value?.result?.[key]?.isPercentage) {
		return `${roundAnyNumber(raw, 2)}%`
	}
	return roundAnyNumber(raw)
}

function formatMedianComparison(val) {
	if (val == null) return "—"
	const pct = (val * 100).toFixed(1)
	return pct > 0 ? `+${pct}%` : `${pct}%`
}
</script>

<template>
	<div class="content">
		<!-- Left Panel -->
		<div class="left-panel">
			<div v-if="pending" class="state-msg">
				<Text variant="body">{{ t("common.loading") }}</Text>
			</div>
			<div v-else-if="error" class="state-msg state-error">
				<Text variant="body">{{ t("fa.financials.error", { message: error.message }) }}</Text>
			</div>

			<div v-else-if="analysis?.result" class="metrics-cols">
				<div v-for="groupKey in analysis.groups" :key="groupKey" class="metrics-group">
					<Text variant="label" tone="muted">{{ groupLabel(groupKey) }}</Text>
					<hr>

					<template v-for="(val, key) in analysis.result" :key="key">
						<div v-if="val.group === groupKey" class="metric-row">
							<Text variant="body-sm">{{ metricLabel(key) }}</Text>
							<Text variant="body-sm" weight="medium"
								:class="styleMedianSignal(val.value, val.median, val.valueAboveMedianIsGood)">
								{{ formatMetricValue(key, val.value) }}
							</Text>
							<Text variant="body-sm" tone="purple">
								{{ formatMetricValue(key, val.median).toString() || '—' }}
							</Text>
						</div>
					</template>
				</div>
			</div>
		</div>

		<!-- Right Panel -->
		<div class="right-panel">
			<div class="quality-block">
				<div>
					<Text variant="label" tone="muted">{{ t("fa.financials.qualityScore") }}</Text>
					<hr>
				</div>

				<div class="score-cards">
					<div :class="['score-bubble', (analysis?.median_comparison ?? 0) > 0 ? 'sc--pos' : 'sc--neg']">
						<Text variant="h2" class="sc-val">{{ analysis?.quality_score ?? "—" }}</Text>
						<Text variant="body-sm" tone="muted">{{ t("fa.financials.score") }}</Text>
					</div>
					<div :class="['score-bubble', (analysis?.median_comparison ?? 0) > 0 ? 'sc--pos' : 'sc--neg']">
						<Text variant="h2" class="sc-val">{{ formatMedianComparison(analysis?.median_comparison)
						}}</Text>
						<Text variant="body-sm" tone="muted">{{ t("fa.financials.higherThanAverage") }}</Text>
					</div>
				</div>

				<ChartSingleBar :value="analysis?.quality_score ?? 0" :fillAnimation="true" :duration="900"
					:thickness="5">
				</ChartSingleBar>
			</div>

			<!-- GRAPH -->
			<div>
				<img :src="graph" :alt="t('fa.financials.chartAlt')">
			</div>
		</div>
	</div>

	<!-- FA freshness — under the analysis, client-only (SSR TZ mismatch) -->
	<div v-if="isHydrated && (updatedAge || fiscalPeriod)" class="fa-freshness">
		<Text v-if="updatedAge" variant="label" tone="muted">
			{{ t("fa.financials.analysisUpdated", { age: updatedAge }) }}
		</Text>
		<Text v-if="fiscalPeriod" variant="label" tone="muted">
			{{ t("fa.financials.fiscalPeriod", { date: fiscalPeriod }) }}
		</Text>
	</div>
</template>

<style scoped>
.content {
	display: grid;
	grid-template-columns: 2fr 1fr;
}

/* ── Layout ── */
.left-panel {
	/* border-right: 1px solid var(--border); */
	padding: 1.5rem;
}

.right-panel {
	display: flex;
	flex-direction: column;
	justify-content: space-between;
}

.right-panel>div:last-child {
	flex: 1;
	display: flex;
}

img {
	width: 100%;
	height: 100%;
	object-fit: fill;

}

/* ── FA freshness — under the metrics ── */
.fa-freshness {
	display: flex;
	flex-direction: column;
	gap: 0.35rem;
	margin-top: 1.5rem;
	padding-top: 0.6rem;
	border-top: 1px solid var(--border);
}

/* ── State messages ── */
.state-msg {
	padding: 2rem 0;
	font-size: 11px;
	letter-spacing: 0.06em;
	color: var(--fg-3);
	font-family: var(--font-main);
}

.state-error {
	color: var(--rose);
}

/* ── Metrics grid ── */
.metrics-cols {
	display: grid;
	grid-template-columns: 1fr 1fr;
	gap: 0 2rem;
}

.metrics-group {
	margin-bottom: 1.5rem;
}

hr {
	border: none;
	height: 1px;
	background-color: var(--border);
}


.metric-row {
	display: grid;
	grid-template-columns: 3fr 1fr 1fr;
	gap: 12px;
	align-items: center;
	padding: 0.38rem 0.4rem;
	transition: background 0.1s;
}

.metric-row:hover {
	background: var(--bg-hover);
}

.val-pos {
	color: var(--teal);
}

.val-neg {
	color: var(--rose);
}

.val-empty {
	color: var(--fg-3);
}

.val-close {
	color: var(--gold);
}


/* ── Quality block ── */
.quality-block {
	padding: 1.5rem;
	border-bottom: 1px solid var(--border);
}

.score-cards {
	display: grid;
	grid-template-columns: 1fr 1fr;
	gap: 0.6rem;
	margin: 1rem 0;
}

.score-bubble {
	display: flex;
	flex-direction: column;
	align-items: center;
	justify-content: center;
	padding: 1rem;
	gap: 0.5rem;
}

.sc--pos {
	border-color: var(--teal);
}

.sc--neg {
	border-color: var(--rose);
}



/* ── Responsive ── */
@media (max-width: 800px) {

	.right-panel {
		border-top: 1px solid var(--border);
	}

	.metrics-cols {
		grid-template-columns: 1fr;
	}
}
</style>
