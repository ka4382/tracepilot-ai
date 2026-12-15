import { defineConfig } from "@playwright/test";
import { resolve } from "node:path";
import { existsSync, mkdirSync } from "node:fs";
const root = resolve(__dirname, "..");
mkdirSync(resolve(root, ".runtime"), { recursive: true });
const python =
  process.env.TRACEPILOT_PYTHON ||
  resolve(
    root,
    process.platform === "win32"
      ? ".venv/Scripts/python.exe"
      : ".venv/bin/python",
  );
const chrome = "C:/Program Files/Google/Chrome/Application/chrome.exe";
export default defineConfig({
  testDir: "./tests",
  workers: 1,
  timeout: 45000,
  use: {
    baseURL: "http://127.0.0.1:8177",
    launchOptions: existsSync(chrome) ? { executablePath: chrome } : {},
    screenshot: "only-on-failure",
  },
  webServer: {
    command:
      '"' +
      python +
      '" -m uvicorn backend.main:app --host 127.0.0.1 --port 8177',
    cwd: root,
    url: "http://127.0.0.1:8177/ready",
    reuseExistingServer: false,
    env: {
      TRACEPILOT_DB: "sqlite:///.runtime/browser-" + Date.now() + ".db",
      TRACEPILOT_PROVIDER: "demo",
      TRACEPILOT_MODEL: "ticketflow-rules-v1",
      TRACEPILOT_QUEUE: "local",
      TRACEPILOT_TOOLS: "local",
    },
  },
});
