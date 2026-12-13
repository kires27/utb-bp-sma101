# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: auth.spec.js >> registering with existing email shows "already exists" error
- Location: tests/e2e/auth.spec.js:3:1

# Error details

```
Error: expect(locator).toContainText(expected) failed

Locator: locator('.error-text')
Expected substring: "An account with this email already exists"
Received string:    "Too many attempts. Please try again shortly."
Timeout: 5000ms

Call log:
  - Expect "toContainText" locator('.error-text') with timeout 5000ms
  - waiting for locator('.error-text')
    11 × locator resolved to <p data-v-88251e54="" class="error-text">Too many attempts. Please try again shortly.</p>
       - unexpected value "Too many attempts. Please try again shortly."

```

```yaml
- paragraph: Too many attempts. Please try again shortly.
```

# Test source

```ts
  1  | import { test, expect } from '@playwright/test';
  2  | 
  3  | test('registering with existing email shows "already exists" error', async ({ page }) => {
  4  | 	const email = `doran86203@diarshop.com`;
  5  | 
  6  | 	await page.goto('/auth/register', { waitUntil: 'networkidle' });
  7  | 
  8  | 	await page.getByPlaceholder('Email or mobile phone number').fill(email);
  9  | 	await page.getByPlaceholder('Password', { exact: true }).fill('Password1');
  10 | 	await page.getByPlaceholder('Confirm password').fill('Password1');
  11 | 
  12 | 	await page.getByRole('button', { name: 'SIGN UP', exact: true }).click();
> 13 | 	await expect(page.locator('.error-text')).toContainText('An account with this email already exists');
     |                                            ^ Error: expect(locator).toContainText(expected) failed
  14 | });
```