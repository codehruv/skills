# ux-scout

An agent skill that explores a website the way a new visitor would and reports what's worth borrowing and what needs fixing, with a screenshot behind every point.

It also shows you the screens people rarely design on purpose. It makes requests fail, come back empty, run slowly or drop offline, only inside its own browser, and records how the page copes.

It's for your own site, or one whose owner has agreed. It won't submit real forms, buy anything, message anyone or load-test.

Try: *"Use ux-scout on our staging site. Walk through finding and booking a room, then show me what happens when search fails."*

```
/plugin install ux-scout --marketplace codehruv/skills
```

You need a browser your agent can control. The fault helper works with [Playwright](https://playwright.dev/), and the report builder needs Python 3.

Questions or problems? [Open an issue](https://github.com/codehruv/skills/issues).
