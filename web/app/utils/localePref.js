import { useToast } from "~/utils/toast"

/**
 * Sync i18n locale with Supabase `user_metadata.locale`.
 * DB value wins over cookie for signed-in users.
 */
export function useLocalePref() {
	const { t, locale, setLocale } = useI18n()
	const switchLocalePath = useSwitchLocalePath()
	const user = useSupabaseUser()
	const client = useSupabaseClient()
	const { showToast } = useToast()

	onMounted(() => {
		const saved = user.value?.user_metadata?.locale
		if (saved && saved !== locale.value) {
			setLocale(saved)
		}
	})

	async function changeLocale(code) {
		if (code === locale.value) return

		const path = switchLocalePath(code)
		await setLocale(code)
		if (path) await navigateTo(path)

		if (!user.value) return

		const { error } = await client.auth.updateUser({
			data: { locale: code },
		})
		if (error) {
			showToast(t("toast.localeSaveFailed"), {
				theme: "error",
			})
		}
	}

	return { changeLocale }
}
