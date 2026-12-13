<script setup>
import { useLocalizedUri } from "~/utils/localizedUri"

const uri = useLocalizedUri()
const route = useRoute()

await navigateTo(
	uri.tool.fa_financials(route.params.symbol),
	{ replace: true }
)
</script>

<template />