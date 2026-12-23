// Helpers for scouting a site with Playwright. They change only what this browser sends and receives.
import { mkdir } from "node:fs/promises";
import { join } from "node:path";

const READS = new Set(["GET", "HEAD", "OPTIONS"]);

/**
 * Block every request that could change something. Call it before opening a page.
 * `allow` takes regular expressions tested on the URL, or functions given the request.
 */
export async function guardWrites(context, { allow = [] } = {}) {
  const blocked = [];
  const allowed = (request) =>
    allow.some((rule) => (typeof rule === "function" ? rule(request) : new RegExp(rule.source, rule.flags.replace(/[gy]/g, "")).test(request.url())));
  await context.route(/.*/, (route) => {
    const request = route.request();
    if (READS.has(request.method()) || allowed(request)) return route.fallback();
    blocked.push(`${request.method()} ${request.url().split("?")[0]}`);
    return route.abort("blockedbyclient");
  });
  return { blocked };
}

/**
 * Run one action under one fault, take before, during and after screenshots, then remove the fault.
 * kind: "error" | "empty" | "slow" | "broken" | "offline"
 * writes: true makes "error" and "broken" apply to requests that send data. They never reach the server.
 */
export async function runFault(page, options) {
  const { kind, name = kind, match, act, shots = "shots", change, writes = false, status = 500, delay = 8000 } = options;
  const settle = options.settle ?? (kind === "slow" ? Math.min(3000, delay / 3) : 2000);
  if (!["error", "empty", "slow", "broken", "offline"].includes(kind)) throw new Error(`Unknown fault: ${kind}`);
  if (typeof act !== "function") throw new Error("Pass `act`, the action to repeat under the fault.");
  if (kind !== "offline" && !(match instanceof RegExp)) throw new Error("Pass `match`, a regular expression for the request to affect.");
  if (kind === "empty" && typeof change !== "function") throw new Error("Pass `change`, which turns the real JSON into an empty version.");

  if (writes && !["error", "broken"].includes(kind)) throw new Error("`writes` works only with error or broken, so nothing is ever sent.");

  await mkdir(shots, { recursive: true });
  const saved = [];
  const shot = async (stage) => {
    const path = join(shots, `${name}-${stage}.png`);
    await page.screenshot({ path });
    saved.push(path);
  };
  const urls = [];
  const pending = new Set();
  const problems = [];
  const context = page.context();
  const pattern = match && new RegExp(match.source, match.flags.replace(/[gy]/g, ""));

  const applyFault = async (route) => {
    const request = route.request();
    if (writes ? READS.has(request.method()) : request.method() !== "GET") return route.fallback();
    if (kind === "slow") {
      urls.push(request.url());
      await new Promise((resolve) => setTimeout(resolve, delay));
      return route.fallback();
    }
    if (kind === "broken") {
      urls.push(request.url());
      return route.abort("connectionfailed");
    }
    if (kind === "error") {
      urls.push(request.url());
      // Without these headers, a cross-origin page would see a network failure instead of the status.
      const origin = request.headers().origin;
      const cors = origin ? { "access-control-allow-origin": origin, "access-control-allow-credentials": "true" } : {};
      return route.fulfill({ status, headers: cors, contentType: "application/json", body: '{"error":"Simulated failure"}' });
    }
    const response = await route.fetch();
    const json = change(await response.json());
    urls.push(request.url());
    return route.fulfill({ response, json });
  };
  const handler = (route) => {
    // The page may close or navigate away while a request is held, which is fine.
    const work = applyFault(route).catch((error) => {
      problems.push(error.message.split("\n")[0]);
      return route.abort().catch(() => {});
    });
    pending.add(work);
    return work.finally(() => pending.delete(work));
  };
  const countFailed = (request) => urls.push(request.url());

  await shot("before");
  let offline = false;
  let actError = null;
  try {
    if (kind === "offline") {
      page.on("requestfailed", countFailed);
      await context.setOffline(true);
      offline = await page.evaluate(() => navigator.onLine === false);
    } else {
      await page.route(pattern, handler);
    }
    // Not awaited to the end: a click that waits for a slow page would hide the waiting state.
    const action = Promise.resolve()
      .then(act)
      .catch((error) => {
        actError = error.message.split("\n")[0];
      });
    await Promise.race([action, page.waitForTimeout(settle)]);
    await page.waitForTimeout(settle);
    await shot("during");
    if (kind === "slow") await Promise.all([...pending]);
    await action;
  } finally {
    if (kind === "offline") {
      await context.setOffline(false);
      page.off("requestfailed", countFailed);
    } else {
      await page.unroute(pattern, handler);
    }
  }
  await page.waitForTimeout(1500);
  await shot("after");
  const hits = urls.length;
  return { kind, hits, offline, proven: hits > 0 || offline, urls: [...new Set(urls)], shots: saved, actError, problems };
}
