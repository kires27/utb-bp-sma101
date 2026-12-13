<script setup>
import { computed, ref } from "vue"
import { useLocalePref } from "~/utils/localePref"

const { t, locale, locales } = useI18n()
const { changeLocale } = useLocalePref()

const open = ref(false)

const available = computed(() => {
	const source = Array.isArray(locales) ? locales : locales.value
	return (source || []).map((item) =>
		typeof item === "string" ? { code: item, name: item } : item,
	)
})

function choose(code) {
	open.value = false
	changeLocale(code)
}
</script>

<template>
	<div class="lang-wrap" @mouseenter="open = true" @mouseleave="open = false">
		<button class="lang-btn" :aria-label="t('header.language')" @click="open = !open">
			<Icon name="material-symbols:translate" width="18" height="18" />
			<span class="lang-code">{{ locale }}</span>
		</button>
		<DropdownMenu align="end" :open="open">
			<button v-for="item in available" :key="item.code" class="menu-item"
				:class="{ active: item.code === locale }" @click="choose(item.code)">
				{{ item.name }}
			</button>
		</DropdownMenu>
	</div>
</template>

<style scoped>
.lang-wrap {
	position: relative;
	display: flex;
	align-items: center;
}

.lang-btn {
	display: inline-flex;
	align-items: center;
	gap: 0.4rem;
	border: 1px solid var(--border);
	background: none;
	color: var(--fg-2);
	cursor: pointer;
	padding: 0.35rem 0.6rem;
	font-size: 12px;
	text-transform: uppercase;
	letter-spacing: 0.05em;
}

.lang-btn:hover {
	color: var(--fg);
	border-color: var(--border-hi);
}

.menu-item {
	background: none;
	border: none;
	color: var(--fg-2);
	cursor: pointer;
	text-align: left;
	padding: 0.6rem 0.9rem;
	font-size: 13px;
}

.menu-item:hover,
.menu-item.active {
	background: var(--bg-hover);
	color: var(--fg);
}
</style>
