/*
 * Optional visual + interaction smoke test.
 * Terminal A: npm run preview  (http://127.0.0.1:58238/)
 * Terminal B: npm install && npm run test:ui
 */
import { createRequire } from "node:module";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const require = createRequire(import.meta.url);
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
let playwright;
try {
  playwright = require("playwright-core");
} catch (error) {
  playwright = require(path.join(os.tmpdir(), "birthday-playwright", "node_modules", "playwright-core"));
}

const { chromium } = playwright;
const baseUrl = process.env.BASE_URL || "http://127.0.0.1:58238/";
const outDir = path.join(root, "tools", "preview");
fs.mkdirSync(outDir, { recursive: true });

const chromeCandidates = [
  process.env.CHROME_PATH,
  "C:/Program Files/Google/Chrome/Application/chrome.exe",
  "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe",
  "C:/Program Files/Microsoft/Edge/Application/msedge.exe",
  "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
  "/usr/bin/google-chrome",
  "/usr/bin/chromium",
  "/usr/bin/chromium-browser",
].filter(Boolean);
const executablePath = chromeCandidates.find((candidate) => fs.existsSync(candidate));
if (!executablePath) {
  throw new Error("未找到 Chrome 或 Edge。请通过 CHROME_PATH 环境变量指定浏览器路径。");
}
const browser = await chromium.launch({
  executablePath,
  headless: true,
  args: ["--mute-audio", "--hide-scrollbars"],
});

const results = [];
let failed = false;
function check(name, condition, detail) {
  const ok = Boolean(condition);
  if (!ok) failed = true;
  results.push({ name, ok, detail: detail || "" });
  console.log(`${ok ? "PASS" : "FAIL"}  ${name}${detail ? " — " + detail : ""}`);
}

function watch(page, label) {
  const errors = [];
  page.on("pageerror", (error) => errors.push("pageerror: " + error.message));
  page.on("console", (message) => {
    if (message.type() === "error") errors.push("console: " + message.text());
  });
  page.on("requestfailed", (request) => errors.push("requestfailed: " + request.url() + " " + (request.failure()?.errorText || "")));
  page.on("response", (response) => {
    if (response.status() >= 400) errors.push(`HTTP ${response.status()}: ${response.url()}`);
  });
  return errors;
}

const shot = async (page, name, options = {}) => {
  await page.screenshot({ path: path.join(outDir, name), ...options });
};

async function scrollToSection(page, id, wait = 950) {
  await page.evaluate((sectionId) => {
    const element = document.getElementById(sectionId);
    if (element) element.scrollIntoView({ block: "start", behavior: "instant" });
  }, id);
  await page.waitForTimeout(wait);
}

async function overflowReport(page) {
  return page.evaluate(() => {
    const width = window.innerWidth;
    const nodes = [];
    document.querySelectorAll("body *").forEach((element) => {
      const style = getComputedStyle(element);
      if (style.display === "none" || style.visibility === "hidden" || style.position === "fixed") return;
      if (element.closest(".gallery__track, .petal-layer, .intro, #intro")) return;
      const rect = element.getBoundingClientRect();
      if (rect.width > 1 && (rect.right > width + 1.5 || rect.left < -1.5)) {
        nodes.push({
          tag: element.tagName.toLowerCase(),
          cls: (element.getAttribute("class") || "").slice(0, 80),
          left: Math.round(rect.left),
          right: Math.round(rect.right),
        });
      }
    });
    return {
      viewport: width,
      documentWidth: document.documentElement.scrollWidth,
      bodyWidth: document.body.scrollWidth,
      nodes: nodes.slice(0, 12),
    };
  });
}

try {
  /* ---------------- Desktop ---------------- */
  const desktop = await browser.newContext({ viewport: { width: 1440, height: 1000 }, locale: "zh-CN" });
  const desktopPage = await desktop.newPage();
  const desktopErrors = watch(desktopPage, "desktop");
  await desktopPage.goto(baseUrl, { waitUntil: "networkidle" });
  await desktopPage.waitForTimeout(600);
  await shot(desktopPage, "desktop-01-intro.png");

  check("intro is a visible dialog", await desktopPage.locator("#intro").isVisible());
  check("intro primary button has focus", await desktopPage.evaluate(() => document.activeElement?.id === "introOpen"));
  check("site behind intro is inert", await desktopPage.locator("#site").evaluate((element) => element.hasAttribute("inert")));
  check(
    "fonts loaded",
    await desktopPage.evaluate(() => document.fonts.status === "loaded" && [...document.fonts].every((font) => font.status === "loaded")),
    await desktopPage.evaluate(() => [...document.fonts].map((font) => `${font.family}:${font.status}`).join(", "))
  );

  await desktopPage.click("#introOpen");
  await desktopPage.waitForTimeout(1800);
  check("intro closes after opening", await desktopPage.locator("#intro").evaluate((element) => element.hidden));
  check("hero title gets focus after opening", await desktopPage.evaluate(() => document.activeElement?.id === "heroTitle"));
  check("music toggle reports playing", (await desktopPage.locator("#soundToggle").getAttribute("aria-pressed")) === "true",
    "toast: " + (await desktopPage.locator("#toast").textContent()));
  await shot(desktopPage, "desktop-02-hero.png");

  const sectionShots = ["letter", "memories", "wishes", "wish", "closing"];
  for (const id of sectionShots) {
    await scrollToSection(desktopPage, id);
    await shot(desktopPage, `desktop-${id}.png`);
  }

  // Flip a wish
  await scrollToSection(desktopPage, "wishes");
  await desktopPage.locator(".wish-card").first().click();
  await desktopPage.waitForTimeout(900);
  check("wish card flips open", (await desktopPage.locator(".wish-card").first().getAttribute("aria-pressed")) === "true");
  await shot(desktopPage, "desktop-wishes-flipped.png");

  // Blow out all candles manually
  await scrollToSection(desktopPage, "wish");
  const candleCount = await desktopPage.locator(".candle").count();
  check("five candles render", candleCount === 5, String(candleCount));
  for (let index = 0; index < candleCount; index += 1) {
    await desktopPage.locator(".candle").nth(index).click();
    await desktopPage.waitForTimeout(120);
  }
  await desktopPage.waitForTimeout(750);
  check("blowing out all candles reveals the wish", await desktopPage.locator("#cakeResult").isVisible());
  check("cake zero state is exposed", (await desktopPage.locator(".candle.is-out").count()) === 5);
  await shot(desktopPage, "desktop-wish-blown.png");
  await desktopPage.click("#cakeButton");
  await desktopPage.waitForTimeout(520);
  check("relight button lights every candle", (await desktopPage.locator(".candle.is-lit").count()) === 5);
  check("relighting hides wish message", await desktopPage.locator("#cakeResult").evaluate((element) => element.hidden));

  // Progress and side nav
  check("scroll progress has advanced", await desktopPage.locator("#progressBar").evaluate((el) => {
    const match = /matrix\(([^,]+)/.exec(getComputedStyle(el).transform);
    return match ? Number(match[1]) > 0.2 : false;
  }));

  // Share fallback copies the URL on desktop
  await scrollToSection(desktopPage, "closing");
  await desktop.grantPermissions(["clipboard-read", "clipboard-write"], { origin: new URL(baseUrl).origin });
  await desktopPage.click("#shareButton");
  await desktopPage.waitForTimeout(500);
  const clipboard = await desktopPage.evaluate(() => navigator.clipboard.readText().catch(() => ""));
  check("share copies a link on desktop", clipboard.includes(new URL(baseUrl).host), clipboard);
  await shot(desktopPage, "desktop-share-toast.png");

  // Sound toggle
  await desktopPage.click("#soundToggle");
  await desktopPage.waitForTimeout(300);
  check("sound toggle pauses music", (await desktopPage.locator("#soundToggle").getAttribute("aria-pressed")) === "false");
  await desktopPage.click("#soundToggle");
  await desktopPage.waitForTimeout(400);
  check("sound toggle resumes music", (await desktopPage.locator("#soundToggle").getAttribute("aria-pressed")) === "true");

  // Replay intro
  await desktopPage.click("#replayButton");
  await desktopPage.waitForTimeout(500);
  check("replay reopens the letter", await desktopPage.locator("#intro").isVisible());
  await shot(desktopPage, "desktop-replay-intro.png");
  await desktopPage.click("#introQuiet");
  await desktopPage.waitForTimeout(1400);
  check("quiet open skips music", (await desktopPage.locator("#soundToggle").getAttribute("aria-pressed")) === "false");

  check("desktop has no console/page/resource errors", desktopErrors.length === 0, desktopErrors.join(" | "));
  const desktopOverflow = await overflowReport(desktopPage);
  check("desktop has no document-level overflow", desktopOverflow.documentWidth <= desktopOverflow.viewport + 1, JSON.stringify(desktopOverflow));
  await desktop.close();

  /* ---------------- Mobile ---------------- */
  const mobile = await browser.newContext({
    viewport: { width: 390, height: 844 },
    deviceScaleFactor: 2,
    isMobile: true,
    hasTouch: true,
    locale: "zh-CN",
    userAgent: "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1",
  });
  const mobilePage = await mobile.newPage();
  const mobileErrors = watch(mobilePage, "mobile");
  await mobilePage.goto(baseUrl, { waitUntil: "networkidle" });
  await mobilePage.waitForTimeout(500);
  await shot(mobilePage, "mobile-01-intro.png");
  const introMetrics = await mobilePage.evaluate(() => {
    const node = document.querySelector(".intro__inner");
    const buttons = [...node.querySelectorAll("button")];
    const rect = node.getBoundingClientRect();
    const buttonBottom = Math.max(...buttons.map((button) => button.getBoundingClientRect().bottom));
    return { top: rect.top, bottom: rect.bottom, viewportHeight: innerHeight, buttonBottom, scrollHeight: document.querySelector("#intro").scrollHeight };
  });
  check("mobile intro buttons fit within the first viewport", introMetrics.top >= 0 && introMetrics.buttonBottom <= introMetrics.viewportHeight, JSON.stringify(introMetrics));

  await mobilePage.tap("#introQuiet");
  await mobilePage.waitForTimeout(1300);
  await shot(mobilePage, "mobile-02-hero.png");
  const heroOverflow = await overflowReport(mobilePage);
  check("mobile hero has no document-level overflow", heroOverflow.documentWidth <= 391, JSON.stringify(heroOverflow));
  check("quiet opening leaves music paused", (await mobilePage.locator("#soundToggle").getAttribute("aria-pressed")) === "false");

  for (const id of sectionShots) {
    await scrollToSection(mobilePage, id);
    await shot(mobilePage, `mobile-${id}.png`);
  }

  // mobile horizontal gallery can actually scroll
  await scrollToSection(mobilePage, "memories");
  const galleryBefore = await mobilePage.locator("#galleryTrack").evaluate((element) => element.scrollLeft);
  await mobilePage.locator("#galleryTrack").evaluate((element) => element.scrollTo({ left: 240, behavior: "instant" }));
  await mobilePage.waitForTimeout(350);
  const galleryAfter = await mobilePage.locator("#galleryTrack").evaluate((element) => element.scrollLeft);
  check("mobile gallery scrolls horizontally", galleryAfter > galleryBefore, `${galleryBefore} -> ${galleryAfter}`);
  await shot(mobilePage, "mobile-memories-scrolled.png");

  // Flip a wish by touch
  await scrollToSection(mobilePage, "wishes");
  await mobilePage.locator(".wish-card").nth(1).tap();
  await mobilePage.waitForTimeout(900);
  check("mobile wish card flips on tap", (await mobilePage.locator(".wish-card").nth(1).getAttribute("aria-pressed")) === "true");
  await shot(mobilePage, "mobile-wishes-flipped.png");

  await scrollToSection(mobilePage, "wish");
  await mobilePage.locator("#cakeButton").tap();
  await mobilePage.waitForTimeout(900);
  check("mobile one-tap blow reveals the wish", await mobilePage.locator("#cakeResult").isVisible());
  await shot(mobilePage, "mobile-wish-blown.png");
  await mobilePage.locator("#cakeButton").tap();
  await mobilePage.waitForTimeout(200);

  // Replay + music on mobile
  await scrollToSection(mobilePage, "closing");
  await mobilePage.locator("#replayButton").tap();
  await mobilePage.waitForTimeout(400);
  await mobilePage.locator("#introOpen").tap();
  await mobilePage.waitForTimeout(1700);
  check("mobile music starts from the opening gesture", (await mobilePage.locator("#soundToggle").getAttribute("aria-pressed")) === "true",
    "toast: " + (await mobilePage.locator("#toast").textContent()));
  check("mobile has no console/page/resource errors", mobileErrors.length === 0, mobileErrors.join(" | "));

  // Let every reveal element fire, then take a full-page reference screenshot.
  await mobilePage.evaluate(async () => {
    const delay = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
    const height = document.documentElement.scrollHeight;
    for (let y = 0; y <= height; y += 500) {
      window.scrollTo({ top: y, behavior: "instant" });
      await delay(90);
    }
    window.scrollTo({ top: 0, behavior: "instant" });
  });
  await mobilePage.waitForTimeout(900);
  await shot(mobilePage, "mobile-00-full.png", { fullPage: true });

  const mobileOverflow = await overflowReport(mobilePage);
  check("mobile final page has no document-level overflow", mobileOverflow.documentWidth <= 391, JSON.stringify(mobileOverflow));

  // Tablet snapshot
  const tablet = await browser.newContext({ viewport: { width: 768, height: 1024 }, locale: "zh-CN" });
  const tabletPage = await tablet.newPage();
  const tabletErrors = watch(tabletPage, "tablet");
  await tabletPage.goto(baseUrl, { waitUntil: "networkidle" });
  await tabletPage.waitForTimeout(300);
  await tabletPage.locator("#introQuiet").click();
  await tabletPage.waitForTimeout(1400);
  await shot(tabletPage, "tablet-hero.png");
  const tabletOverflow = await overflowReport(tabletPage);
  check("tablet has no document-level overflow", tabletOverflow.documentWidth <= 769, JSON.stringify(tabletOverflow));
  check("tablet has no console/page/resource errors", tabletErrors.length === 0, tabletErrors.join(" | "));

  const linkedPage = await tablet.newPage();
  await linkedPage.setViewportSize({ width: 814, height: 848 });
  await linkedPage.goto(new URL("#letter", baseUrl).href, { waitUntil: "networkidle" });
  await linkedPage.locator("#introOpen").click();
  await linkedPage.locator("#intro").waitFor({ state: "hidden" });
  // Allow any smooth scroll initiated during the opening to settle.
  await linkedPage.waitForTimeout(900);
  const heroPosition = await linkedPage.locator("#heroTitle").evaluate((title) => {
    const rect = title.getBoundingClientRect();
    const headerBottom = document.querySelector("#topbar").getBoundingClientRect().bottom;
    return { y: window.scrollY, visible: rect.height > 0 && rect.top >= headerBottom && rect.bottom <= innerHeight };
  });
  check("opening from #letter shows the hero at the page top", heroPosition.y === 0 && heroPosition.visible, JSON.stringify(heroPosition));
  await linkedPage.locator('.hero__actions a[href="#letter"]').click();
  await linkedPage.waitForFunction(() => {
    const rect = document.querySelector("#letterTitle").getBoundingClientRect();
    return location.hash === "#letter" && scrollY > 0 && rect.top >= 0 && rect.bottom <= innerHeight;
  });
  check("the hero link reaches the letter after opening from #letter", true);
  await tablet.close();

  // Reduced-motion visitors get a short open transition and no falling petals.
  const calm = await browser.newContext({
    viewport: { width: 390, height: 844 },
    reducedMotion: "reduce",
    isMobile: true,
    hasTouch: true,
    locale: "zh-CN",
  });
  const calmPage = await calm.newPage();
  const calmErrors = watch(calmPage, "reduced-motion");
  await calmPage.goto(baseUrl, { waitUntil: "networkidle" });
  await calmPage.waitForTimeout(250);
  await calmPage.locator("#introOpen").tap();
  await calmPage.waitForTimeout(450);
  check("reduced-motion opening finishes promptly", await calmPage.locator("#intro").evaluate((element) => element.hidden));
  check(
    "reduced-motion shows all revealed content",
    await calmPage.evaluate(() => {
      const nodes = Array.from(document.querySelectorAll(".reveal"));
      return nodes.length > 0 && nodes.every((node) => node.classList.contains("is-visible"));
    })
  );
  check("reduced-motion suppresses falling petals", (await calmPage.locator(".petal").count()) === 0);
  check("reduced-motion has no console/page/resource errors", calmErrors.length === 0, calmErrors.join(" | "));
  await calm.close();

  await mobile.close();
} catch (error) {
  failed = true;
  console.error("QA RUN FAILED:", error);
} finally {
  await browser.close();
  fs.writeFileSync(path.join(outDir, "qa-results.json"), JSON.stringify({ failed, results }, null, 2));
  console.log(`\n${results.filter((item) => item.ok).length}/${results.length} checks passed.${failed ? " Review failures above." : " All good."}`);
  process.exitCode = failed ? 1 : 0;
}
