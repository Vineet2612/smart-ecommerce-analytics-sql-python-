import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
test("register, log in, browse, buy, and find recommendations", async ({
  page,
}) => {
  const email = `shop-${Date.now()}@example.com`;
  await page.goto("/register");
  await page.getByLabel("First name").fill("Demo");
  await page.getByLabel("Last name").fill("Shopper");
  await page.getByLabel("Email", { exact: true }).fill(email);
  await page.getByLabel("Password").fill("GoodPassword123");
  await page.getByLabel("City").fill("Delhi");
  await page.getByLabel("State").fill("Delhi");
  await page.getByRole("button", { name: "Create account" }).click();
  await expect(page).toHaveURL(/products/);
  await page.getByRole("button", { name: "Log out" }).click();
  await page.getByRole("link", { name: "Sign in" }).click();
  await page.getByLabel("Email", { exact: true }).fill(email);
  await page.getByLabel("Password").fill("GoodPassword123");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page).toHaveURL(/products/);
  await page.getByRole("textbox", { name: "Search products" }).fill("Mouse");
  await expect(
    page.getByRole("link", { name: "View Wireless Mouse" }),
  ).toBeVisible();
  await expect(page).toHaveURL(/q=Mouse/);
  await page.reload();
  await expect(
    page.getByRole("textbox", { name: "Search products" }),
  ).toHaveValue("Mouse");
  await page.getByRole("link", { name: "View Wireless Mouse" }).click();
  await page.getByRole("button", { name: "Add to bag" }).click();
  await page.getByRole("link", { name: "View bag" }).click();
  await page.getByRole("button", { name: "Continue to checkout" }).click();
  await page.getByRole("button", { name: "Place order", exact: true }).click();
  await expect(
    page.getByRole("heading", { name: "Your order is in." }),
  ).toBeVisible();
  await page.getByRole("link", { name: "Your orders", exact: true }).click();
  await expect(page.getByText("pending", { exact: true })).toBeVisible();
  await page.getByRole("link", { name: "For you", exact: true }).click();
  await expect(
    page.getByRole("heading", { name: "Picked with you in mind." }),
  ).toBeVisible();
  await expect(page.getByText("WHY THIS PICK").first()).toBeVisible();
  const results = await new AxeBuilder({ page }).analyze();
  expect(results.violations).toEqual([]);
});
test("home and mobile catalog are accessible", async ({ page }) => {
  await page.goto("/");
  await expect(
    page.getByRole("heading", { name: "Everyday favorites" }),
  ).toBeVisible();
  await page.screenshot({
    path: "../docs/screenshots/home.png",
    fullPage: true,
  });
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/products");
  await expect(
    page.getByRole("heading", { name: "The collection" }),
  ).toBeVisible();
  await page.screenshot({
    path: "../docs/screenshots/mobile.png",
    fullPage: true,
  });
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBeTruthy();
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
});
