// End-to-end user journeys — a real browser driving the real app.
// The backend runs with FAKE_VISION=1, so every scan returns the
// "Test Mart / 200.0 / Shopping" fixture deterministically.

import { test, expect } from '@playwright/test'

// A tiny valid PNG (1x1 white pixel) used as the uploaded "receipt".
const PNG_1PX = Buffer.from(
  'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==',
  'base64',
)

const uniqueEmail = (tag) => `${tag}-${Date.now()}@e2e.test`

async function registerAndLand(page, email) {
  await page.goto('/register')
  await page.getByLabel(/email/i).fill(email)
  await page.getByLabel(/password/i).fill('password123')
  await page.getByRole('button', { name: /create account/i }).click()
  await expect(page).toHaveURL(/\/app$/)
}

async function uploadReceipt(page) {
  const chooserPromise = page.waitForEvent('filechooser')
  await page.getByText(/scan a receipt/i).click()
  const chooser = await chooserPromise
  await chooser.setFiles({ name: 'receipt.png', mimeType: 'image/png', buffer: PNG_1PX })
}

test('landing page shows hero and CTAs', async ({ page }) => {
  await page.goto('/')
  await expect(page.getByRole('heading', { level: 1 })).toContainText(/read by ai/i)
  await expect(page.getByRole('link', { name: /start scanning/i })).toBeVisible()
})

test('register → dashboard → scan → expense appears', async ({ page }) => {
  await registerAndLand(page, uniqueEmail('scan'))

  await uploadReceipt(page)

  // Fake-vision fixture data appears once the scan completes.
  await expect(page.getByText('Test Mart')).toBeVisible({ timeout: 15_000 })
  // Precise locator: 'Shopping' also appears in the category summary,
  // so target the pill on the expense row specifically (strict mode).
  await expect(page.locator('.cat-pill', { hasText: 'Shopping' })).toBeVisible()
})

test('view original receipt photo in the modal', async ({ page }) => {
  await registerAndLand(page, uniqueEmail('photo'))
  await uploadReceipt(page)
  await expect(page.getByText('Test Mart')).toBeVisible({ timeout: 15_000 })

  await page.getByLabel(/view receipt photo/i).click()
  const modal = page.getByRole('dialog')
  await expect(modal).toBeVisible()
  await expect(modal.locator('img')).toBeVisible()

  await page.keyboard.press('Escape') // accessibility: esc closes
  await expect(modal).not.toBeVisible()
})

test('wrong password shows an error message', async ({ page }) => {
  const email = uniqueEmail('badpw')
  await registerAndLand(page, email)
  await page.getByRole('button', { name: /logout/i }).click()

  await page.goto('/login')
  await page.getByLabel(/email/i).fill(email)
  await page.getByLabel(/password/i).fill('wrong-password')
  await page.getByRole('button', { name: /log in/i }).click()

  await expect(page.getByRole('alert')).toContainText(/incorrect email or password/i)
})

test('logout protects /app and users are isolated', async ({ page }) => {
  // User A scans a receipt.
  await registerAndLand(page, uniqueEmail('alice'))
  await uploadReceipt(page)
  await expect(page.getByText('Test Mart')).toBeVisible({ timeout: 15_000 })

  // Logout → /app redirects to login.
  await page.getByRole('button', { name: /logout/i }).click()
  await page.goto('/app')
  await expect(page).toHaveURL(/\/login$/)

  // User B's dashboard is empty (no leakage from A).
  await registerAndLand(page, uniqueEmail('bob'))
  await expect(page.getByText(/no receipts yet/i)).toBeVisible()
})
