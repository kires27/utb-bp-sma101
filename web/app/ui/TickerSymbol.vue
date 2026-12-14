<script setup>
import { computed, ref, watch } from 'vue'

const props = defineProps({
	ticker: { type: String, required: true },
	name: { type: String, default: '' },
	size: { type: Number, default: 64 },
	round: { type: Boolean, default: false },
	gradient: { type: Boolean, default: false },
	// Public Storage URL (stock.logo). Empty / failed -> letter avatar.
	logo: { type: String, default: '' },
})

// Logo failed to load -> letter avatar. Reset when the URL changes.
const logoFailed = ref(false)
watch(() => props.logo, () => {
	logoFailed.value = false
})

const showLogo = computed(() => !!props.logo && !logoFailed.value)
const logoAlt = computed(() => props.name || props.ticker)

// Generate deterministic color
function stringToColor(str) {
	let hash = 0
	for (let i = 0; i < str.length; i++) {
		hash = str.charCodeAt(i) + ((hash << 5) - hash)
	}
	return `hsl(${hash % 360}, 70%, 60%)`
}

// Complementary gradient color
function complementColor(hue) {
	const complementHue = (hue + 40) % 360
	return `hsl(${complementHue}, 70%, 60%)`
}

const letter = computed(() => props.ticker.charAt(0).toUpperCase())

const backgroundStyle = computed(() => {
	const baseColor = stringToColor(props.ticker)
	if (!props.gradient) return { '--bg': baseColor }

	const hueMatch = baseColor.match(/\d+/)
	const hue = hueMatch ? parseInt(hueMatch[0]) : 200
	const gradientColor = complementColor(hue)

	return {
		'--bg1': baseColor,
		'--bg2': gradientColor,
	}
})
</script>

<template>
	<div class="auto-icon" :class="{ round, 'has-logo': showLogo }" :style="{
		width: `${size}px`,
		height: `${size}px`,
		fontSize: `${size / 1.5}px`,
		...backgroundStyle,
	}">
		<img v-if="showLogo" class="logo-img" :src="logo" :alt="logoAlt"
			loading="lazy" @error="logoFailed = true" />
		<template v-else>{{ letter }}</template>
	</div>
</template>

<style scoped>
.auto-icon {
	display: flex;
	align-items: center;
	justify-content: center;
	color: white;
	font-weight: bold;
	user-select: none;
	/* Small proportional rounding (≈8px at default 64px); `round` prop still overrides to 50%. */
	border-radius: 10%;
	background: var(--bg, hsl(210, 70%, 60%));
	background: linear-gradient(135deg, var(--bg1, var(--bg)), var(--bg2, var(--bg)));
}

.auto-icon.round {
	border-radius: 50%;
}

/* Stored logos are opaque squares with the brand background baked in —
   they fill the avatar box (same box size as the letter avatar). */
.auto-icon.has-logo {
	overflow: hidden;
}

.logo-img {
	display: block;
	width: 100%;
	height: 100%;
	object-fit: cover;
}
</style>
