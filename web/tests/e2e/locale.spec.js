import { test, expect } from '@playwright/test';

test('switching locale adds prefix, persists, and updates lang', async ({ page }) => {
	await page.goto('/');
	await expect(page).toHaveURL(/\/fundamental-analysis$/);
	await expect(page.locator('html')).toHaveAttribute('lang', 'en-US');

	await page.getByRole('button', { name: 'Language' }).hover();
	await page.getByRole('button', { name: 'Čeština' }).click();

	await expect(page).toHaveURL(/\/cs\/fundamental-analysis$/);
	await expect(page.locator('html')).toHaveAttribute('lang', 'cs-CZ');

	await page.reload();
	await expect(page.locator('html')).toHaveAttribute('lang', 'cs-CZ');

	await page.getByRole('button', { name: 'Jazyk' }).hover();
	await page.getByRole('button', { name: 'English' }).click();
	await expect(page).toHaveURL(/\/fundamental-analysis$/);
	await expect(page.locator('html')).toHaveAttribute('lang', 'en-US');
});

test('czech deep link renders czech chrome', async ({ page }) => {
	await page.goto('/cs/watchlist');
	await expect(page.locator('html')).toHaveAttribute('lang', 'cs-CZ');
	await page.getByRole('button', { name: 'Jazyk' }).hover();
	await expect(page.getByRole('button', { name: 'English' })).toBeVisible();
});
