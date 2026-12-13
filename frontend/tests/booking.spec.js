import { randomUUID } from 'node:crypto'
import { mkdir } from 'node:fs/promises'
import { resolve } from 'node:path'
import { expect, test } from '@playwright/test'

const password = 'local-browser-test-password'
const screenshots = process.env.CAPTURE_SCREENSHOTS
const run = randomUUID().slice(0, 8)

async function capture(page, name) {
  if (!screenshots) return
  await mkdir(resolve('../screenshots'), { recursive: true })
  await page.screenshot({ path: resolve('../screenshots', `${name}.png`), fullPage: true, animations: 'disabled' })
}

async function signIn(page, email, secret) {
  await page.goto('/')
  await page.getByLabel('Email').fill(email)
  await page.getByLabel('Password').fill(secret)
  await page.getByRole('button', { name: 'Sign in', exact: true }).click()
  await expect(page.getByRole('heading', { name: 'Find your next event.' })).toBeVisible()
}

test('administrator manages events and a buyer books and cancels tickets', async ({ baseURL, browser, page, request }) => {
  const email = process.env.E2E_ADMIN_EMAIL
  const secret = process.env.E2E_ADMIN_PASSWORD
  expect(email, 'Set E2E_ADMIN_EMAIL to a test administrator on the local API').toBeTruthy()
  expect(secret, 'Set E2E_ADMIN_PASSWORD to the test administrator password').toBeTruthy()

  await signIn(page, email, secret)
  await page.getByRole('link', { name: 'Admin' }).click()
  await expect(page.getByRole('heading', { name: 'Manage events' })).toBeVisible()
  await page.getByRole('button', { name: 'New event' }).click()

  const eventName = screenshots ? 'After Hours Jazz' : `After Hours Jazz ${run}`
  const starts = new Date(Date.now() + 5 * 86400000)
  const localStart = new Date(starts.getTime() - starts.getTimezoneOffset() * 60000).toISOString().slice(0, 16)
  const form = page.locator('form').filter({ has: page.getByLabel('Event code') })
  await form.getByLabel('Event code').fill(`JAZZ-${run}`)
  await form.getByLabel('Name', { exact: true }).fill(eventName)
  await form.getByLabel('Venue').fill('Blue Note Hall')
  await form.getByLabel('Category').fill('concert')
  await form.getByLabel('Start time').fill(localStart)
  await form.getByLabel('Ticket price (₹)').fill('35')
  await form.getByLabel('Initial seats').fill('12')
  await form.getByRole('button', { name: 'Create event' }).click()
  await expect(page.getByText('Event created.')).toBeVisible()
  const eventRow = page.getByRole('article').filter({ hasText: eventName }).last()
  await eventRow.getByRole('button', { name: 'Edit' }).click()
  await form.getByLabel('Ticket price (₹)').fill('39')
  await form.getByRole('button', { name: 'Save changes' }).click()
  await expect(page.getByText('Event updated.')).toBeVisible()
  await eventRow.getByRole('button', { name: 'Add seats' }).click()
  await eventRow.getByLabel('Seats', { exact: true }).fill('8')
  await eventRow.getByRole('button', { name: 'Confirm seats' }).click()
  await expect(eventRow.getByText('20 seats available')).toBeVisible()

  const login = await request.post('/api/auth/login', { data: { email, password: secret } })
  expect(login.ok()).toBeTruthy()
  const { access_token: token } = await login.json()
  const headers = { Authorization: `Bearer ${token}` }
  const disposable = {
    code: `TEMP-${run}`, name: `Temporary event ${run}`, venue: 'Test Hall',
    category: 'theatre', starts_at: starts.toISOString(), ticket_price: '1.00', seats_available: 1,
  }
  expect((await request.post('/api/events', { headers, data: disposable })).ok()).toBeTruthy()
  await page.reload()
  const temporary = page.getByRole('article').filter({ hasText: disposable.name })
  page.once('dialog', (dialog) => dialog.accept())
  await temporary.getByRole('button', { name: 'Delete' }).click()
  await expect(page.getByText('Event deleted.')).toBeVisible()
  await expect(temporary).toHaveCount(0)

  if (screenshots) {
    for (const [key, name, venue, category, price, seats, days] of [
      ['DESIGN', 'Ideas in Motion', 'The Foundry', 'conference', '62.00', 48, 7],
      ['COURT', 'City League Finals', 'Eastside Arena', 'sports', '28.00', 30, 9],
      ['THEATRE', 'The Quiet Hour', 'Studio Lantern', 'theatre', '24.00', 0, 11],
    ]) {
      const data = {
        code: `${key}-${run}`, name, venue, category, ticket_price: price, seats_available: seats,
        starts_at: new Date(Date.now() + days * 86400000).toISOString(),
      }
      expect((await request.post('/api/events', { headers, data })).ok()).toBeTruthy()
    }
    await page.reload()
    await expect(page.getByText('Ideas in Motion')).toBeVisible()
    await capture(page, 'admin')
  }

  const buyer = await browser.newPage({ baseURL, viewport: { width: 1440, height: 1000 } })
  await buyer.goto('/')
  await buyer.getByRole('button', { name: 'New here? Create an account' }).click()
  await buyer.getByLabel('Name', { exact: true }).fill('Demo Buyer')
  await buyer.getByLabel('Email').fill(`buyer-${run}@example.com`)
  await buyer.getByLabel('Password').fill(password)
  await buyer.getByRole('button', { name: 'Create account', exact: true }).click()
  await expect(buyer.getByRole('link', { name: 'Admin' })).toHaveCount(0)
  await expect(buyer.getByRole('heading', { name: 'Upcoming events' })).toBeVisible()
  if (screenshots) {
    await expect(buyer.getByRole('button', { name: 'Sold out' })).toBeDisabled()
    await capture(buyer, 'events')
  }
  await buyer.getByLabel('Event name').fill(eventName)
  await buyer.getByRole('button', { name: 'Search' }).click()
  await expect(buyer.getByRole('heading', { name: 'Search results' })).toBeVisible()
  const card = buyer.getByRole('article').filter({ hasText: eventName }).last()
  await expect(card.getByText('₹39.00')).toBeVisible()
  await card.getByRole('button', { name: 'Book', exact: true }).click()
  await card.getByLabel(`Tickets for ${eventName}`).fill('2')
  await card.getByRole('button', { name: 'Confirm booking' }).click()
  await expect(card.getByText('18 seats available')).toBeVisible()
  await buyer.getByRole('link', { name: 'My Bookings' }).click()
  await expect(buyer.getByText('2 × tickets · ₹78.00')).toBeVisible()
  await capture(buyer, 'bookings')
  buyer.once('dialog', (dialog) => dialog.accept())
  await buyer.getByRole('button', { name: 'Cancel booking' }).click()
  await expect(buyer.getByRole('article').getByText('cancelled', { exact: true })).toBeVisible()
  await expect(buyer.getByRole('button', { name: 'Cancel booking' })).toHaveCount(0)
  await buyer.getByRole('link', { name: 'Events', exact: true }).click()
  await expect(buyer.getByRole('article').filter({ hasText: eventName }).last().getByText('20 seats available')).toBeVisible()
  await buyer.setViewportSize({ width: 390, height: 844 })
  await expect(buyer.getByRole('heading', { name: 'Upcoming events' })).toBeVisible()
  expect(await buyer.evaluate(() => document.documentElement.scrollWidth)).toBe(390)
  await capture(buyer, 'events-mobile')
  await buyer.close()
})
