<script setup>
import { useLocalizedUri } from "~/utils/localizedUri"
import { Icon } from '@iconify/vue'
import { validateRegistrationInput } from '#shared/validators/user-registration'

const uri = useLocalizedUri()

const { t } = useI18n()

const route = useRoute()

const action = computed(() => route.params.action)

const isLogin = computed(() => action.value === 'login')

if (!['login', 'register'].includes(action.value)) {
	throw createError({
		statusCode: 404
	})
}

const supabase = useSupabaseClient();

const email = ref('');
const password = ref('');
const confirmPassword = ref('');
const rememberMe = ref(false);
const loading = ref(false);
const error = ref('');
const info = ref('');
const showPasswordChecks = ref(false)

const handlePasswordFocus = () => {
	showPasswordChecks.value = true
}

const passwordChecks = computed(() => {
	return validateRegistrationInput('', password.value).checks
})

// Centralized error message extraction — handles the fact that
// statusMessage can be sanitized in production, so we prefer
// data.message (set explicitly on the server) as the source of truth.
const extractErrorMessage = (err, fallback) => {
	return (
		err?.data?.data?.message ||
		err?.data?.statusMessage ||
		err?.message ||
		fallback
	)
}

// #shared returns raw messages; map the known ones to auth.* keys
// at this call site so the validators stay locale-agnostic.
const VALIDATION_ERROR_KEYS = {
	'Please enter a valid email': 'auth.errors.invalidEmail',
	'Password must be at least 8 characters': 'auth.errors.passwordLength',
	'Password must contain lowercase and uppercase letters':
		'auth.errors.passwordCase',
	'Password must contain a number': 'auth.errors.passwordNumber',
}

const translateValidationErrors = (errors) => {
	return Object.values(errors)
		.map((message) =>
			VALIDATION_ERROR_KEYS[message]
				? t(VALIDATION_ERROR_KEYS[message])
				: message,
		)
		.join(', ')
}

const handleSubmit = async () => {
	if (isLogin.value) {
		if (!email.value || !password.value) {
			error.value = t('auth.errors.fillAllFields')
			return
		}

		loading.value = true
		error.value = ''
		info.value = ''

		try {
			const { data, error: authError } = await supabase.auth.signInWithPassword({
				email: email.value,
				password: password.value
			})

			if (authError) {
				error.value = authError.message
			} else {
				info.value = t('auth.info.loginSuccess')
				navigateTo(uri.home)
			}
		} catch (err) {
			error.value =
				err instanceof Error ? err.message : t('auth.errors.unknown')
		} finally {
			loading.value = false
		}
	} else {
		const validation = validateRegistrationInput(email.value, password.value)

		if (!validation.isValid) {
			error.value = translateValidationErrors(validation.errors)
			return
		}

		if (password.value !== confirmPassword.value) {
			error.value = t('auth.errors.passwordMismatch')
			return
		}

		loading.value = true
		error.value = ''
		info.value = ''

		try {
			await $fetch('/api/user/create', {
				method: 'POST',
				body: { email: email.value, password: password.value },
			})

			info.value = t('auth.info.registrationSuccess')
		} catch (err) {
			error.value = extractErrorMessage(err, t('auth.errors.registrationFailed'))
		} finally {
			loading.value = false
		}
	}
}

// GOOGLE LOGIN — DEACTIVATED
// (re-enable: uncomment + re-enable Google provider in Supabase Auth)
// const handleGoogleLogin = async () => {
// 	const { error: googleError } = await supabase.auth.signInWithOAuth({
// 		provider: 'google'
// 	})
// 	if (googleError) error.value = googleError.message
// }

const handleForgotPassword = async () => {
	if (!email.value) {
		error.value = t('auth.errors.emailRequired')
		return
	}

	loading.value = true
	error.value = ''
	info.value = ''

	try {
		const { error: resetError } = await supabase.auth.resetPasswordForEmail(email.value, {
			redirectTo: `${window.location.origin}/reset-password`
		})

		if (resetError) {
			error.value = resetError.message
		} else {
			info.value = t('auth.info.resetEmailSent')
		}
	} catch (err) {
		error.value =
			err instanceof Error ? err.message : t('auth.errors.unknown')
	} finally {
		loading.value = false
	}
}
</script>

<template>
	<Container hAlign="center">
		<Section class="auth-section">
			<div class="card">
				<Text variant="h3">{{ isLogin ? t('auth.signIn') : t('auth.signUp') }}</Text>

				<form class="form" @submit.prevent="handleSubmit">
					<div class="form-group">
						<Text variant="label">{{ t('auth.emailOrPhone') }}</Text>
						<Input v-model="email" type="text" :placeholder="t('auth.emailOrPhonePlaceholder')" autocomplete="username" />
					</div>

					<div class="form-group">
						<Text variant="label">{{ t('auth.password') }}</Text>
						<Input v-model="password" type="password" :placeholder="t('auth.password')"
							:autocomplete="isLogin ? 'current-password' : 'new-password'" @focus="handlePasswordFocus" />
						<Transition name="fade-slide">
							<div v-if="!isLogin && showPasswordChecks" class="password-checks">
								<div class="check-row" :class="{ met: passwordChecks.case }">
									<Icon :icon="passwordChecks.case
										? 'material-symbols:check-circle'
										: 'material-symbols:check-circle-outline'" width="16" height="16" />
									<Text variant="body-sm" tone="muted">{{ t('auth.passwordChecks.case') }}</Text>
								</div>
								<div class="check-row" :class="{ met: passwordChecks.length }">
									<Icon :icon="passwordChecks.length
										? 'material-symbols:check-circle'
										: 'material-symbols:check-circle-outline'" width="16" height="16" />
									<Text variant="body-sm" tone="muted">{{ t('auth.passwordChecks.length') }}</Text>
								</div>
								<div class="check-row" :class="{ met: passwordChecks.number }">
									<Icon :icon="passwordChecks.number
										? 'material-symbols:check-circle'
										: 'material-symbols:check-circle-outline'" width="16" height="16" />
									<Text variant="body-sm" tone="muted">{{ t('auth.passwordChecks.number') }}</Text>
								</div>
							</div>
						</Transition>
					</div>

					<div class="form-group" v-if="!isLogin">
						<Text variant="label">{{ t('auth.confirmPassword') }}</Text>
						<Input v-model="confirmPassword" type="password" :placeholder="t('auth.confirmPassword')" autocomplete="new-password" />
					</div>

					<div class="row" v-if="isLogin">
						<Checkbox v-model="rememberMe" :label="t('auth.rememberMe')" />
						<NuxtLink>
							<Text variant="label" tone="muted" link @click.prevent="handleForgotPassword">{{ t('auth.forgotPassword') }}</Text>
						</NuxtLink>
					</div>

					<p v-if="error" class="error-text">{{ error }}</p>
					<p v-if="info" class="info-text">{{ info }}</p>

					<Button variant="primary" wide type="submit" :disabled="loading">
						{{ loading ? t('auth.pleaseWait') : (isLogin ? t('auth.signInUpper') : t('auth.signUpUpper')) }}
					</Button>

					<!-- GOOGLE LOGIN — DEACTIVATED
					(re-enable: uncomment + re-enable Google provider in Supabase Auth)
					<div class="or-text">
						<Text variant="label" tone="muted">or</Text>
					</div>


					<Button type="button" wide @click="handleGoogleLogin">
						<Icon icon="material-icon-theme:google" width="20" height="20" />
						<Text variant="body-sm">
							Continue with Google
						</Text>
					</Button>
					-->

					<NuxtLink :to="isLogin ? uri.user.register : uri.user.login">
						<Button wide>
							<Text variant="body-sm">
								{{ isLogin ? t('auth.createAccount') : t('auth.haveAccount') }}
							</Text>
						</Button>
					</NuxtLink>
				</form>
			</div>
		</Section>
	</Container>

	<Footer :fullMode="false"></Footer>
</template>

<style scoped>

.card {
	width: 420px;
	background: linear-gradient(180deg, var(--bg-card), var(--bg-2));
	border: 1px solid var(--border-hi);
	padding: 2rem;
	margin-top: 1rem;
}

.form {
	display: flex;
	flex-direction: column;
	gap: 1rem;
	padding-top: 15px;
}

.form-group {
	display: flex;
	flex-direction: column;
	gap: 0.4rem;
}

.row {
	display: flex;
	justify-content: space-between;
	font-size: 11px;
	color: var(--fg-3);
}

.or-text {
	text-align: center;
}

.error-text {
	font-size: 12px;
	color: var(--rose);
	text-align: center;
}

.info-text {
	font-size: 12px;
	color: var(--teal);
	text-align: center;
}

.password-checks {
	display: flex;
	flex-direction: column;
	gap: 0.3rem;
	padding-top: 0.2rem;
}

.check-row {
	display: flex;
	align-items: center;
	gap: 0.4rem;
	color: var(--fg-3);
}

.check-row.met {
	color: var(--teal);
}

.fade-slide-enter-active {
	transition: all 0.25s ease-out;
}

.fade-slide-leave-active {
	transition: all 0.15s ease-in;
}

.fade-slide-enter-from {
	opacity: 0;
	transform: translateY(-6px);
}

.fade-slide-leave-to {
	opacity: 0;
	transform: translateY(-6px);
}
</style>
