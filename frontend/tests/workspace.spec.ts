import { test, expect } from "@playwright/test";
import { mkdirSync } from "node:fs";
import { resolve } from "node:path";
const capture = process.env.TRACEPILOT_CAPTURE === "1";
const out = resolve(__dirname, "../../docs/screenshots");
test("investigate, inspect citations, approve, export and review benchmark", async ({
  page,
}) => {
  await page.setViewportSize({ width: 1440, height: 980 });
  await page.goto("/");
  await page.getByRole("button", { name: "Investigate sample" }).click();
  await expect(
    page.getByText("awaiting review", { exact: true }),
  ).toBeVisible();
  await expect(
    page.getByRole("heading", { name: "Execution timeline" }),
  ).toBeVisible();
  await page.getByText("Tool call statistics", { exact: true }).click();
  await expect(
    page.getByRole("cell", { name: "search logs", exact: true }),
  ).toBeVisible();
  await page.getByText("request trace", { exact: false }).first().click();
  if (capture) {
    mkdirSync(out, { recursive: true });
    await page.screenshot({
      path: resolve(out, "investigation.png"),
      fullPage: true,
    });
  }
  await page.getByRole("button", { name: "Open report" }).click();
  await page.getByRole("button", { name: "Approve recommendation" }).click();
  await expect(page.getByText(/Verification passed/)).toBeVisible();
  const [file] = await Promise.all([
    page.waitForEvent("download"),
    page.getByRole("link", { name: "Export JSON" }).click(),
  ]);
  expect(file.suggestedFilename()).toMatch(/^tracepilot-.*\.json$/);
  await page.getByRole("button", { name: /Overview/ }).click();
  await expect(
    page.getByRole("button", { name: /Bookings stalled/ }).first(),
  ).toBeVisible();
  await expect(
    page.getByRole("heading", { name: "Reported causes" }),
  ).toBeVisible();
  if (capture)
    await page.screenshot({
      path: resolve(out, "overview.png"),
      fullPage: true,
    });
  await page.getByRole("button", { name: /Evaluation/ }).click();
  await expect(
    page.getByRole("cell", { name: "Agent", exact: true }).first(),
  ).toBeVisible();
  if (capture)
    await page.screenshot({
      path: resolve(out, "evaluation.png"),
      fullPage: true,
    });
});
test("mobile custom upload, theme and history", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  await page.getByRole("button", { name: "Toggle navigation" }).click();
  await page.getByRole("button", { name: /New incident/ }).click();
  await page.getByLabel("Sample scenario").selectOption("");
  await page.getByLabel("Description").fill("Worker emitted an isolated alert");
  await page.getByLabel(/Synthetic log file/).setInputFiles({
    name: "sample.log",
    mimeType: "text/plain",
    buffer: Buffer.from("Heartbeat completed"),
  });
  await page.getByRole("button", { name: "Start investigation" }).click();
  await page.getByRole("button", { name: "Open report" }).click();
  await expect(
    page.getByRole("heading", { name: "abstain", exact: true }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Toggle theme" }).click();
  await expect(page.locator(".shell")).toHaveClass(/light/);
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBeTruthy();
  if (capture)
    await page.screenshot({
      path: resolve(out, "mobile-report.png"),
      fullPage: true,
    });
  await page.getByRole("button", { name: "Toggle navigation" }).click();
  await page.getByRole("button", { name: /History/ }).click();
  await page.getByLabel("Filter this page").fill("isolated alert");
  await expect(
    page.getByRole("button", { name: "Worker emitted an isolated alert" }),
  ).toBeVisible();
});
