<script setup>
definePageMeta({
	options: {
		footerFullSize: true
	},
	middleware: 'auth'
})

import { computed, ref, watch } from 'vue'
import { useToast } from "~/utils/toast"

const { t } = useI18n()

const _user = useSupabaseUser()

// Mock user data
const user = ref({
	name: 'Jan Svoboda',
	handle: '@jsvoboda',
	memberSince: '2024',
	plan: 'Pro Plan',
	planStatus: 'active',
	renewalDate: '2027-04-01',
	email: 'j.svoboda@example.com',
	bio: '',
	timezone: 'Europe/Prague (CET+1)',
	passwordLastChanged: '2026-01-14',
	passwordStrength: 'STRONG'
})

// Form state
const form = ref({
	fullName: 'Jan Svoboda',
	email: 'j.svoboda@example.com',
	bio: '',
	timezone: 'Europe/Prague (CET+1)',
	currentPassword: '',
	newPassword: '',
	confirmPassword: ''
})

// Settings state
const settings = ref({
	// Channels
	inAppAlerts: true,
	emailNotifications: true,

	// Watchlist & Price
	priceThresholdAlerts: true,
	volumeAnomalies: false,

	// Reports
	dailyDigest: true,
	screenerMatches: false,

	// Congress & Fundamental
	congressFilings: true,
	ratioDriftFlags: true,

	// Digest Schedule
	digestFrequency: 'Daily',
	digestTime: '07:00 CET',

	// Display - Appearance
	theme: 'Terminal Dark',
	density: 'Default',
	fontSize: '13px',

	// Display - Data Formatting
	currency: 'USD ($)',
	numberFormat: '1,234.56',
	dateFormat: 'YYYY-MM-DD',
	tickerStrip: true,

	// Display - Dashboard
	defaultView: 'Financials',
	chartType: 'Candlestick'
})

// Sessions mock data
const sessions = ref([
	{
		id: 1,
		device: 'Chrome 124 · macOS 14',
		location: 'Frenštát pod Radhoštěm, CZ',
		isCurrent: true,
		time: 'Now',
		icon: '⊞'
	},
	{
		id: 2,
		device: 'Firefox 125 · Windows 11',
		location: 'Prague, CZ',
		isCurrent: false,
		time: '2026-04-17',
		icon: '⊞'
	},
	{
		id: 3,
		device: 'Safari · macOS 15',
		location: 'Ostrava, CZ',
		isCurrent: false,
		time: '2026-04-10',
		icon: '⊡'
	}
])

// 2FA status
const twoFAMethods = computed(() => [
	{
		name: t('settings.security.twofa.methods.authenticator'),
		desc: t('settings.security.twofa.methods.authenticatorDesc'),
		status: t('settings.security.twofa.status.active'),
		isActive: true
	},
	{
		name: t('settings.security.twofa.methods.sms'),
		desc: t('settings.security.twofa.methods.smsDesc'),
		status: t('settings.security.twofa.status.notSet'),
		isActive: false
	}
])

// Notification groups
const priceAlertRows = computed(() => [
	{
		title: t('settings.notifications.watchlist.priceThreshold'),
		desc: t('settings.notifications.watchlist.priceThresholdDesc'),
		channel: t('settings.notifications.channel.inApp'),
		key: 'priceThresholdAlerts'
	}
])

const reportRows = computed(() => [
	{
		title: t('settings.notifications.reports.dailyDigest'),
		desc: t('settings.notifications.reports.dailyDigestDesc'),
		channel: t('settings.notifications.channel.email'),
		key: 'dailyDigest'
	},
	{
		title: t('settings.notifications.reports.screenerMatches'),
		desc: t('settings.notifications.reports.screenerMatchesDesc'),
		channel: t('settings.notifications.channel.inApp'),
		key: 'screenerMatches'
	}
])

const congressRows = computed(() => [
	{
		title: t('settings.notifications.congress.filings'),
		desc: t('settings.notifications.congress.filingsDesc'),
		channel: t('settings.notifications.channel.inApp'),
		key: 'congressFilings'
	}
])

const digestFrequencyOptions = computed(() => [
	{ value: 'Daily', label: t('settings.notifications.schedule.frequencyOptions.daily') },
	{ value: 'Weekly (Mon)', label: t('settings.notifications.schedule.frequencyOptions.weeklyMon') },
	{ value: 'Disabled', label: t('settings.notifications.schedule.frequencyOptions.disabled') }
])

const densityOptions = computed(() => [
	{ value: 'Compact', label: t('settings.appearance.densityOptions.compact') },
	{ value: 'Default', label: t('settings.appearance.densityOptions.standard') },
	{ value: 'Relaxed', label: t('settings.appearance.densityOptions.relaxed') }
])

const defaultViewOptions = computed(() => [
	{ value: 'Financials', label: t('settings.fundamental.viewOptions.financials') },
	{ value: 'Intrinsic Value', label: t('settings.fundamental.viewOptions.intrinsicValue') },
	{ value: 'Stock Profile', label: t('settings.fundamental.viewOptions.stockProfile') }
])

// Dirty state tracking
const isDirty = ref(false)
const markDirty = () => { isDirty.value = true }

watch(form, markDirty, { deep: true })
watch(settings, markDirty, { deep: true })

// Toast notification
const { showToast } = useToast()

// Actions
const saveChanges = () => {
	isDirty.value = false
	showToast(t('settings.toast.saved'))
}

const discardChanges = () => {
	isDirty.value = false
}

const updatePassword = () => {
	showToast(t('settings.toast.passwordUpdated'))
	form.value.currentPassword = ''
	form.value.newPassword = ''
	form.value.confirmPassword = ''
}

const revokeSession = (id) => {
	sessions.value = sessions.value.filter(s => s.id !== id)
}

const revokeAllSessions = () => {
	sessions.value = sessions.value.filter(s => s.isCurrent)
}

const selectChip = (group, value) => {
	settings.value[group] = value
	markDirty()
}

const exportData = () => {
	showToast(t('settings.toast.exportStarted'))
}

const resetSettings = () => {
	showToast(t('settings.toast.reset'))
}

const deleteAccount = () => {
	showToast(t('settings.toast.deleteRequested'))
}


</script>

<template>
	<div class="settings-page">
		<!-- Header -->
		<div class="page-header">
			<Text variant="label">{{ t('settings.header.label') }}</Text>
			<Text variant="h3">{{ t('settings.header.title') }}</Text>
		</div>

		<!-- PROFILE -->
		<div class="settings-section animate-fade-up">
			<Text variant="label" class="section-title">{{ t('settings.profile.title') }}</Text>
			<div class="block">
				<!-- Identity Row -->
				<div class="identity-row">
					<div class="identity-info">
						<div class="identity-name">{{ _user?.email }}</div>
						<div class="plan-tag">
							<span class="dot dot--running"></span>
							{{ user.plan }}
						</div>
					</div>
					<div class="identity-actions">
						<div class="renewal-date">
							{{ t('settings.profile.renewal', { date: user.renewalDate }) }}
						</div>
						<Button size="sm">{{ t('settings.profile.managePlan') }}</Button>
					</div>
				</div>

				<!-- Form Rows -->
				<div class="row">
					<Text variant="label" class="row-label">{{ t('settings.profile.email') }}</Text>
					<div class="row-field">
						<Input v-model="form.email" type="email" />
					</div>
					<div></div>
				</div>
			</div>
		</div>

		<!-- SECURITY -->
		<div class="settings-section animate-fade-up animate-delay-1">
			<Text variant="label" class="section-title">{{ t('settings.security.title') }}</Text>
			<div class="block">
				<!-- Password -->
				<Text variant="label" class="sub-label">{{ t('settings.security.password.title') }}</Text>
				<div class="row">
					<Text variant="label" class="row-label">{{ t('settings.security.password.current') }}</Text>
					<div class="row-field">
						<Input v-model="form.currentPassword" type="password" placeholder="••••••••••••" autocomplete="current-password" />
					</div>
					<div></div>
				</div>
				<div class="row">
					<Text variant="label" class="row-label">{{ t('settings.security.password.new') }}</Text>
					<div class="row-field">
						<Input v-model="form.newPassword" type="password" :placeholder="t('settings.security.password.newPlaceholder')" autocomplete="new-password" />
					</div>
					<div></div>
				</div>
				<div class="row">
					<Text variant="label" class="row-label">{{ t('settings.security.password.confirm') }}</Text>
					<div class="row-field">
						<Input v-model="form.confirmPassword" type="password" :placeholder="t('settings.security.password.confirmPlaceholder')" autocomplete="new-password" />
					</div>
					<div><Button size="sm" variant="primary" @click="updatePassword">{{ t('settings.security.password.update') }}</Button></div>
				</div>
				<div class="password-meta">
					<span class="password-meta-text">
						{{ t('settings.security.password.lastChanged', { date: user.passwordLastChanged }) }}
					</span>
				</div>

				<!-- 2FA -->
				<Text variant="label" class="sub-label">{{ t('settings.security.twofa.title') }}</Text>
				<div class="twofa-header">
					<span class="dot dot--running"></span>
					<div class="twofa-header-info">
						<div class="twofa-header-title">{{ t('settings.security.twofa.enabled') }}</div>
						<div class="twofa-header-desc">{{ t('settings.security.twofa.enabledDesc') }}</div>
					</div>
					<Button variant="danger" size="sm">{{ t('settings.security.twofa.disable') }}</Button>
				</div>
				<div class="twofa-method" v-for="method in twoFAMethods" :key="method.name">
					<div class="twofa-method-info">
						<div class="twofa-method-name">{{ method.name }}</div>
						<div class="twofa-method-desc">{{ method.desc }}</div>
					</div>
					<span class="method-tag" :class="{ 'method-tag--active': method.isActive }">{{
						method.status }}</span>
				</div>

			</div>
		</div>

		<!-- NOTIFICATIONS -->
		<div class="settings-section animate-fade-up animate-delay-2">
			<Text variant="label" class="section-title">{{ t('settings.notifications.title') }}</Text>
			<div class="block">
				<!-- Channels -->
				<Text variant="label" class="sub-label">{{ t('settings.notifications.channels.title') }}</Text>
				<div class="row">
					<Text variant="label" class="row-label">{{ t('settings.notifications.channels.inApp') }}</Text>
					<div class="row-value row-value--small">{{ t('settings.notifications.channels.inAppDesc') }}</div>
					<Toggle v-model="settings.inAppAlerts" />
				</div>
				<div class="row">
					<Text variant="label" class="row-label">{{ t('settings.notifications.channels.email') }}</Text>
					<div class="row-value row-value--small">{{ form.email }}</div>
					<Toggle v-model="settings.emailNotifications" />
				</div>

				<!-- Watchlist & Price -->
				<Text variant="label" class="sub-label">{{ t('settings.notifications.watchlist.title') }}</Text>
				<div class="notif-row" v-for="item in priceAlertRows" :key="item.title">
					<div class="notif-info">
						<div class="notif-title">{{ item.title }}</div>
						<div class="notif-desc">{{ item.desc }}</div>
					</div>
					<div class="notif-channel">{{ item.channel }}</div>
					<Toggle v-model="settings[item.key]" />
				</div>

				<!-- Reports -->
				<Text variant="label" class="sub-label">{{ t('settings.notifications.reports.title') }}</Text>
				<div class="notif-row" v-for="item in reportRows" :key="item.title">
					<div class="notif-info">
						<div class="notif-title">{{ item.title }}</div>
						<div class="notif-desc">{{ item.desc }}</div>
					</div>
					<div class="notif-channel">{{ item.channel }}</div>
					<Toggle v-model="settings[item.key]" />
				</div>

				<!-- Congress & Fundamental -->
				<Text variant="label" class="sub-label">{{ t('settings.notifications.congress.title') }}</Text>
				<div class="notif-row" v-for="item in congressRows" :key="item.title">
					<div class="notif-info">
						<div class="notif-title">{{ item.title }}</div>
						<div class="notif-desc">{{ item.desc }}</div>
					</div>
					<div class="notif-channel">{{ item.channel }}</div>
					<Toggle v-model="settings[item.key]" />
				</div>

				<!-- Digest Schedule -->
				<Text variant="label" class="sub-label">{{ t('settings.notifications.schedule.title') }}</Text>
				<div class="row">
					<Text variant="label" class="row-label">{{ t('settings.notifications.schedule.frequency') }}</Text>
					<div class="row-field">
						<Select v-model="settings.digestFrequency" :options="digestFrequencyOptions" />
					</div>
					<div></div>
				</div>
				<div class="row">
					<Text variant="label" class="row-label">{{ t('settings.notifications.schedule.deliveryTime') }}</Text>
					<div class="row-field">
						<Select v-model="settings.digestTime"
							:options="['07:00 CET', '08:00 CET', '09:00 CET', '18:00 CET']" />
					</div>
					<div></div>
				</div>
			</div>
		</div>

		<!-- DISPLAY -->
		<div class="settings-section animate-fade-up animate-delay-3">
			<Text variant="label" class="section-title">{{ t('settings.display.title') }}</Text>
			<div class="block">
				<!-- Appearance -->
				<Text variant="label" class="sub-label">{{ t('settings.appearance.title') }}</Text>
				<div class="row">
					<Text variant="label" class="row-label">{{ t('settings.appearance.theme') }}</Text>
					<div class="chips">
						<button v-for="opt in ['Terminal Dark', 'Dim', 'Light']" :key="opt" class="chip"
							:class="{ 'chip--on': settings.theme === opt }" @click="selectChip('theme', opt)">{{ opt
							}}</button>
					</div>
					<div></div>
				</div>
				<div class="row">
					<Text variant="label" class="row-label">{{ t('settings.appearance.density') }}</Text>
					<div class="chips">
						<button v-for="opt in densityOptions" :key="opt.value" class="chip"
							:class="{ 'chip--on': settings.density === opt.value }"
							@click="selectChip('density', opt.value)">{{ opt.label }}</button>
					</div>
					<div></div>
				</div>
				<div class="row">
					<Text variant="label" class="row-label">{{ t('settings.appearance.fontSize') }}</Text>
					<div class="chips">
						<button v-for="opt in ['11px', '13px', '15px']" :key="opt" class="chip"
							:class="{ 'chip--on': settings.fontSize === opt }" @click="selectChip('fontSize', opt)">{{
								opt }}</button>
					</div>
					<div></div>
				</div>

				<!-- Data Formatting -->
				<Text variant="label" class="sub-label">{{ t('settings.formatting.title') }}</Text>
				<div class="row">
					<Text variant="label" class="row-label">{{ t('settings.formatting.currency') }}</Text>
					<div class="row-field">
						<Select v-model="settings.currency"
							:options="['USD ($)', 'EUR (€)', 'CZK (Kč)', 'GBP (£)']" />
					</div>
					<div></div>
				</div>
				<div class="row">
					<Text variant="label" class="row-label">{{ t('settings.formatting.numberFormat') }}</Text>
					<div class="chips">
						<button v-for="opt in ['1,234.56', '1.234,56', '1 234,56']" :key="opt" class="chip"
							:class="{ 'chip--on': settings.numberFormat === opt }"
							@click="selectChip('numberFormat', opt)">{{ opt }}</button>
					</div>
					<div></div>
				</div>
				<div class="row">
					<Text variant="label" class="row-label">{{ t('settings.formatting.dateFormat') }}</Text>
					<div class="chips">
						<button v-for="opt in ['YYYY-MM-DD', 'DD/MM/YYYY', 'MM/DD/YYYY']" :key="opt" class="chip"
							:class="{ 'chip--on': settings.dateFormat === opt }"
							@click="selectChip('dateFormat', opt)">{{ opt }}</button>
					</div>
					<div></div>
				</div>


				<!-- Dashboard -->
				<Text variant="label" class="sub-label">{{ t('settings.fundamental.title') }}</Text>
				<div class="row">
					<Text variant="label" class="row-label">{{ t('settings.fundamental.defaultView') }}</Text>
					<div class="chips">
						<button v-for="opt in defaultViewOptions" :key="opt.value"
							class="chip" :class="{ 'chip--on': settings.defaultView === opt.value }"
							@click="selectChip('defaultView', opt.value)">{{ opt.label }}</button>
					</div>
					<div></div>
				</div>
			</div>
		</div>

		<!-- DANGER -->
		<div class="settings-section animate-fade-up animate-delay-4">
			<Text variant="label" class="section-title section-title--danger">{{ t('settings.account.title') }}</Text>
			<div class="danger-block">
				<div class="danger-row">
					<div>
						<div class="danger-title">{{ t('settings.account.export.title') }}</div>
						<div class="danger-desc">{{ t('settings.account.export.desc') }}</div>
					</div>
					<Button size="sm" @click="exportData">{{ t('settings.account.export.button') }}</Button>
				</div>
				<div class="danger-row">
					<div>
						<div class="danger-title">{{ t('settings.account.reset.title') }}</div>
						<div class="danger-desc">{{ t('settings.account.reset.desc') }}</div>
					</div>
					<Button variant="danger" size="sm" @click="resetSettings">{{ t('settings.account.reset.button') }}</Button>
				</div>
				<div class="danger-row danger-row--delete">
					<div>
						<div class="danger-title danger-title--delete">{{ t('settings.account.delete.title') }}</div>
						<div class="danger-desc">{{ t('settings.account.delete.desc') }}</div>
					</div>
					<Button variant="danger" @click="deleteAccount">{{ t('settings.account.delete.button') }}</Button>
				</div>
			</div>
		</div>

	</div>

	<!-- Save Bar -->
	<Transition name="save-bar">
		<div v-if="isDirty" class="save-bar">
			<div class="save-bar-inner">
				<span class="save-bar-msg">{{ t('settings.saveBar.unsaved') }} <span>{{ t('settings.saveBar.changes') }}</span></span>
				<div class="save-bar-actions">
					<Button size="sm" @click="discardChanges">{{ t('settings.saveBar.discard') }}</Button>
					<Button size="sm" variant="primary" @click="saveChanges">{{ t('settings.saveBar.save') }}</Button>
				</div>
			</div>
		</div>
	</Transition>

	<Footer></Footer>
</template>

<style scoped>
.settings-page {
	max-width: 780px;
	margin: 0 auto;
}

/* Page Header */
.page-header {
	margin-bottom: 3rem;
	margin-top: 3rem;
}

.page-sub {
	font-family: var(--font-main);
	font-size: 13px;
	color: var(--fg-3);
}

/* Section */
.settings-section {
	margin-bottom: 2.75rem;
}

.section-title {
	padding-bottom: 0.6rem;
	border-bottom: 1px solid var(--border);
}

.section-title--danger {
	border-color: rgba(196, 122, 122, 0.2);
}

/* Block */
.block {
	border: 1px solid var(--border);
	border-top: none;
}

/* Rows */
.row {
	display: grid;
	grid-template-columns: 190px 1fr auto;
	align-items: center;
	gap: 1.5rem;
	padding: 0.9rem 1.25rem;
	border-bottom: 1px solid var(--border);
	transition: var(--transition);
}

.row:last-child {
	border-bottom: none;
}

.row:hover {
	background: var(--bg-hover);
}

.row-label {
	flex-shrink: 0;
}

.row-value {
	font-size: 12px;
	color: var(--fg-2);
}

.row-value--small {
	font-size: 10px;
}

.row-field {
	display: flex;
}



/* Identity Row */
.identity-row {
	display: flex;
	align-items: center;
	gap: 1.5rem;
	padding: 1.5rem 1.25rem;
	border-bottom: 1px solid var(--border);
}

.identity-info {
	flex: 1;
}

.identity-name {
	font-size: 15px;
	font-weight: 500;
	margin-bottom: 0.15rem;
}

.plan-tag {
	display: inline-flex;
	align-items: center;
	gap: 0.4rem;
	font-size: 9px;
	letter-spacing: 0.14em;
	text-transform: uppercase;
	padding: 0.2rem 0.55rem;
	background: var(--teal-dim);
	border: 1px solid var(--teal-border);
	color: var(--teal);
}

.identity-actions {
	display: flex;
	flex-direction: column;
	align-items: flex-end;
	gap: 0.5rem;
}

.renewal-date {
	font-size: 10px;
	color: var(--fg-3);
}

/* Password meta */
.password-meta {
	padding: 0.6rem 1.25rem;
	border-bottom: 1px solid var(--border);
}

.password-meta-text {
	font-size: 10px;
	color: var(--fg-3);
	letter-spacing: 0.05em;
}

/* Sub-label */
.sub-label {
	display: block;
	padding: 0.5rem 1.25rem;
	border-bottom: 1px solid var(--border);
}

/* 2FA */
.twofa-header {
	display: flex;
	align-items: center;
	gap: 0.75rem;
	padding: 1rem 1.25rem;
	border-bottom: 1px solid var(--border);
}

.twofa-header-info {
	flex: 1;
}

.twofa-header-title {
	font-size: 12px;
	color: var(--fg);
	margin-bottom: 2px;
}

.twofa-header-desc {
	font-size: 10px;
	color: var(--fg-3);
}

.twofa-method {
	display: flex;
	align-items: center;
	justify-content: space-between;
	padding: 0.85rem 1.25rem;
	border-bottom: 1px solid var(--border);
	transition: var(--transition);
}

.twofa-method:last-child {
	border-bottom: none;
}

.twofa-method:hover {
	background: var(--bg-hover);
}

.twofa-method-info {
	display: flex;
	flex-direction: column;
}

.twofa-method-name {
	font-size: 11px;
	color: var(--fg);
	margin-bottom: 2px;
}

.twofa-method-desc {
	font-size: 10px;
	color: var(--fg-3);
}

.method-tag {
	font-size: 9px;
	letter-spacing: 0.1em;
	text-transform: uppercase;
	padding: 0.2rem 0.5rem;
	border: 1px solid var(--border);
	color: var(--fg-3);
	white-space: nowrap;
}

.method-tag--active {
	background: var(--teal-dim);
	border-color: var(--teal-border);
	color: var(--teal);
}

/* Notifications */
.notif-row {
	display: grid;
	grid-template-columns: 1fr auto auto;
	align-items: center;
	gap: 1.5rem;
	padding: 0.85rem 1.25rem;
	border-bottom: 1px solid var(--border);
}

.notif-row:last-child {
	border-bottom: none;
}

.notif-title {
	font-size: 11px;
	color: var(--fg);
	margin-bottom: 2px;
}

.notif-desc {
	font-size: 10px;
	color: var(--fg-3);
}

.notif-channel {
	font-size: 9px;
	letter-spacing: 0.08em;
	text-transform: uppercase;
	color: var(--fg-3);
	white-space: nowrap;
}

/* Chips */
.chips {
	display: flex;
	gap: 0.4rem;
	flex-wrap: wrap;
}

.chip {
	font-size: 10px;
	letter-spacing: 0.08em;
	text-transform: uppercase;
	padding: 0.28rem 0.7rem;
	border: 1px solid var(--border-hi);
	color: var(--fg-3);
	cursor: pointer;
	transition: var(--transition);
	background: transparent;
	font-family: var(--font-main);
}

.chip:hover {
	color: var(--fg);
	border-color: var(--border-hi);
}

.chip--on {
	background: var(--teal-dim);
	border-color: var(--teal-border);
	color: var(--teal);
}

/* Danger Block */
.danger-block {
	border: 1px solid rgba(196, 122, 122, 0.15);
	border-top: none;
}

.danger-row {
	display: grid;
	grid-template-columns: 1fr auto;
	align-items: center;
	gap: 1.5rem;
	padding: 1rem 1.25rem;
	border-bottom: 1px solid rgba(196, 122, 122, 0.1);
}

.danger-row:last-child {
	border-bottom: none;
}

.danger-row--delete {
	border-top: 1px solid rgba(196, 122, 122, 0.15);
}

.danger-title {
	font-size: 11px;
	color: var(--fg);
	margin-bottom: 3px;
}

.danger-title--delete {
	color: var(--rose);
}

.danger-desc {
	font-size: 10px;
	color: var(--fg-3);
	max-width: 480px;
}

/* Save Bar */
.save-bar {
	position: sticky;
	bottom: 0;
	height: 52px;
	background: rgba(12, 12, 15, 0.97);
	border-top: 1px solid var(--border);
	display: flex;
	align-items: center;
	z-index: 90;
	/* margin-top: 2rem; */
}

/* Save Bar Transition */
.save-bar-enter-active,
.save-bar-leave-active {
	transition: all 0.2s ease;
}

.save-bar-enter-from,
.save-bar-leave-to {
	transform: translateY(100%);
	opacity: 0;
}

.save-bar--visible {
	transform: translateY(0);
}

.save-bar-inner {
	width: 100%;
	max-width: 720px;
	margin: 0 auto;
	padding: 0 2.5rem;
	display: flex;
	align-items: center;
	justify-content: space-between;
}

.save-bar-msg {
	font-size: 11px;
	color: var(--fg-3);
	letter-spacing: 0.05em;
}

.save-bar-msg span {
	color: var(--gold);
}

.save-bar-actions {
	display: flex;
	gap: 0.6rem;
}
</style>
