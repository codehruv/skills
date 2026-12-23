# Faults

Every fault here happens inside your browser. The site's server sees ordinary page views, or nothing at all.

## Which one to use

| Fault | What the browser gets | Questions it answers |
|---|---|---|
| `error` | A 500 for one read request | Is there a message? Does it say what to do? Is there a retry? |
| `empty` | The real reply with its list emptied | Does the page say there's nothing, explain why, and offer a next step? |
| `slow` | The real reply, several seconds late | Is there a sign of progress? Can the visitor still use the page, or cancel? |
| `broken` | A dropped connection for one request | Is it handled like an error, or does the page hang? |
| `offline` | No network at all | Does the page say so, keep what was typed, and recover afterwards? |

These need no interception:

- **Mistyped input:** enter something invalid, move to the next field and don't submit. When does the hint appear, and does it say how to fix it?
- **Reload or Back partway through a form:** is the work still there?
- **Zoom to 200%, or ask for reduced motion:** is anything cut off, or still moving?

## When sending fails

Use this only on the user's own local or test copy. Pass `writes: true` with `error` or `broken`, and `match` for the address the form sends to. The helper answers the request inside the browser and never passes it on, so you can press the final button and nothing is sent.

- Does the page admit that it failed, or claim success anyway?
- Is everything the visitor typed still there?
- Can they press the button twice? `hits` counts the requests the page tried to send, so more than one means duplicates.

On any other site, stop before the button and list this as not covered.

## Using the helper

`scripts/scout.mjs` works on Playwright objects you create, so it runs with any Playwright install.

```js
import { guardWrites, runFault } from "<skill folder>/scripts/scout.mjs";

const context = await browser.newContext({
  viewport: { width: 1440, height: 900 },
  serviceWorkers: "block", // otherwise a service worker can hide requests from interception
});
const guard = await guardWrites(context);
const page = await context.newPage();

// 1. Walk normally first and list the real requests. Don't guess the address.
page.on("request", (r) => {
  if (["fetch", "xhr"].includes(r.resourceType())) console.log(r.method(), r.url());
});

// 2. From a normal screen, repeat one action under one fault.
const result = await runFault(page, {
  kind: "error",
  name: "search-error",
  match: /\/api\/boards/,
  act: () => page.getByRole("button", { name: "Search" }).click(),
  shots: "run/shots",
});
console.log(result); // { kind, hits, offline, proven, urls, shots, actError }
console.log(guard.blocked); // requests the guard stopped
```

- `runFault` saves `-before`, `-during` and `-after` screenshots. "After" is taken once the fault is gone but before any reload, so it shows whether the page recovers by itself.
- Use the finding only if `proven` is `true`, and still look at the images. If before and during are identical, find out why first.
- `actError` means your own click or navigation failed. A page load that fails under `offline` shows the browser's error page, not the site's. Load the page first, then go offline and use it.
- Lost signal often looks like `broken`, not `offline`, because the phone still thinks it's connected. Try both.
- For `empty`, pass `change`, a function that takes the real JSON and returns the emptied version, such as `(d) => ({ ...d, items: [], total: 0 })`. Keep the original shape. A wrong shape tests a bug you made up.
- For `slow`, `delay` sets the wait in milliseconds (default 8000). The "during" shot is taken partway through.
- A cached reply never reaches the fault. If there are no hits, use a search or filter this session hasn't tried yet.
- Pages rendered on the server may have no data request to fail. Use `offline` or a slow page load, and list the rest as not covered.

If the site reads data with POST, as many GraphQL sites do, the guard blocks those reads and the page looks broken. Check what the request does, then allow that one: `guardWrites(context, { allow: [/\/graphql$/] })`. On an endpoint that also accepts changes, pass a function that checks the body: `(request) => !/mutation/.test(request.postData() ?? "")`.

Without Playwright, use your browser tool's own offline and throttling controls. If it can't change replies, skip those faults and list them as not covered.

## Judging what you see

**An error is handled well** when the message sits near what failed, uses plain words, says what to do next, and keeps what the visitor entered.

**An empty state is handled well** when it can't be mistaken for loading or failure, says why it's empty, and gives one useful action.

**Waiting is handled well** when something shows quickly, the layout doesn't jump, and the wait ends in a result or a message, never an endless spinner.

**Being offline is handled well** when the page says so, keeps the visitor's work, and picks up again when the connection returns.
