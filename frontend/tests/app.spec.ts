import { test, expect } from '@playwright/test';

test.describe('ACH Platform Frontend', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('http://localhost:3000');
  });

  test('should redirect to login when not authenticated', async ({ page }) => {
    await expect(page).toHaveURL(/.*auth\/login/);
  });

  test('should show login form', async ({ page }) => {
    await expect(page.locator('text=تسجيل الدخول')).toBeVisible();
    await expect(page.locator('input[type="text"]')).toBeVisible();
    await expect(page.locator('input[type="password"]')).toBeVisible();
  });

  test('should show error for invalid credentials', async ({ page }) => {
    await page.fill('input[type="text"]', 'wronguser');
    await page.fill('input[type="password"]', 'wrongpassword');
    await page.click('button[type="submit"]');
    await expect(page.locator('text=Invalid credentials')).toBeVisible();
  });

  test('should login with valid credentials', async ({ page }) => {
    await page.fill('input[type="text"]', 'admin');
    await page.fill('input[type="password"]', 'achadmin2024');
    await page.click('button[type="submit"]');
    await expect(page).toHaveURL(/.*dashboard/);
  });
});

test.describe('Dashboard Page', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('http://localhost:3000/auth/login');
    await page.fill('input[type="text"]', 'admin');
    await page.fill('input[type="password"]', 'achadmin2024');
    await page.click('button[type="submit"]');
    await page.waitForURL(/.*dashboard/);
  });

  test('should display dashboard title', async ({ page }) => {
    await expect(page.locator('text=لوحة معلومات ACH')).toBeVisible();
  });

  test('should display summary cards', async ({ page }) => {
    await expect(page.locator('text=إجمالي المدين')).toBeVisible();
    await expect(page.locator('text=إجمالي الدائن')).toBeVisible();
    await expect(page.locator('text=عدد الملفات')).toBeVisible();
  });

  test('should display upload section', async ({ page }) => {
    await expect(page.locator('text=رفع ملف ACH')).toBeVisible();
  });
});

test.describe('Exceptions Page', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('http://localhost:3000/auth/login');
    await page.fill('input[type="text"]', 'admin');
    await page.fill('input[type="password"]', 'achadmin2024');
    await page.click('button[type="submit"]');
    await page.goto('http://localhost:3000/exceptions');
  });

  test('should display exceptions page', async ({ page }) => {
    await expect(page.locator('text=الاستثناءات')).toBeVisible();
  });
});

test.describe('Companies Page', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('http://localhost:3000/auth/login');
    await page.fill('input[type="text"]', 'admin');
    await page.fill('input[type="password"]', 'achadmin2024');
    await page.click('button[type="submit"]');
    await page.goto('http://localhost:3000/companies');
  });

  test('should display companies page', async ({ page }) => {
    await expect(page.locator('text=الشركات')).toBeVisible();
  });
});

test.describe('OFAC Page', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('http://localhost:3000/auth/login');
    await page.fill('input[type="text"]', 'admin');
    await page.fill('input[type="password"]', 'achadmin2024');
    await page.click('button[type="submit"]');
    await page.goto('http://localhost:3000/ofac');
  });

  test('should display OFAC page', async ({ page }) => {
    await expect(page.locator('text=فحص OFAC')).toBeVisible();
    await expect(page.locator('text=قوائم العقوبات')).toBeVisible();
  });
});