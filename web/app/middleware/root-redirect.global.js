import { URI } from "~~/shared/constants/routes";

export default defineNuxtRouteMiddleware((to) => {
	const localePath = useLocalePath();
	const home = localePath(URI.home);

	if (to.path === home || to.path === `${home}/`) {
		return navigateTo(localePath(URI.tool.fa));
	}
});
