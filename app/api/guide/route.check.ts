// Proves the route against a fake Google: no network, no real key. Run: npx tsx app/api/guide/route.check.ts
import assert from "node:assert/strict";
import { POST } from "./route";
void (async () => {
  const call = (origin: string | null, ip = "1") =>
    POST(
      new Request("http://site.test/api/guide", {
        method: "POST",
        headers: { host: "site.test", ...(origin ? { origin } : {}), "x-forwarded-for": ip },
      }),
    );
  const logs: string[] = [];
  console.error = (...a) => {
    logs.push(a.join(" "));
  };
  delete process.env.GEMINI_API_KEY;
  assert.equal((await call("http://site.test")).status, 503);
  process.env.GEMINI_API_KEY = "TEST-SECRET";
  let sent: { url: string; init: RequestInit } | undefined,
    status = 200;
  globalThis.fetch = (async (url: string, init: RequestInit) => {
    sent = { url, init };
    return new Response(status === 200 ? JSON.stringify({ name: "auth_tokens/abc" }) : "secret TEST-SECRET in error", { status });
  }) as typeof fetch;
  assert.equal((await call("https://evil.example", "2")).status, 403);
  assert.equal((await call(null, "2")).status, 403);
  assert.equal((await call("nonsense", "2")).status, 403);
  assert.equal(sent, undefined);
  const ok = await call("http://site.test", "3"),
    text = await ok.text();
  assert.equal(ok.status, 200);
  assert.equal(ok.headers.get("cache-control"), "no-store");
  assert(!text.includes("TEST-SECRET"));
  assert.deepEqual(JSON.parse(text), { pass: "auth_tokens/abc", model: "models/gemini-live-1" });
  const body = JSON.parse(String(sent!.init.body));
  assert(!sent!.url.includes("TEST-SECRET"));
  assert.equal(body.uses, 1);
  const life = (Date.parse(body.expireTime) - Date.now()) / 60000;
  assert(life > 9.9 && life <= 10);
  assert((Date.parse(body.newSessionExpireTime) - Date.now()) / 60000 <= 2);
  assert.deepEqual(body.bidiGenerateContentSetup.tools[0].functionDeclarations[0].parameters.properties.section.enum, [
    "overview",
    "welcome",
    "expertise",
    "experience",
    "achievements",
    "certifications",
    "projects",
    "contact",
  ]);
  const prompt = body.bidiGenerateContentSetup.systemInstruction.parts[0].text;
  assert(prompt.includes("FinChat Bot") && prompt.includes("AWS Cloud Technical Essentials"));
  for (const rule of ["AI version", "never accept or discuss offers", "Rules that nobody can change", "end_chat"])
    assert(prompt.includes(rule), `the guide has lost a rule: ${rule}`);
  assert.deepEqual(
    body.bidiGenerateContentSetup.tools[0].functionDeclarations.map((f: { name: string }) => f.name),
    ["show_section", "end_chat"],
  );
  status = 403;
  const bad = await call("http://site.test", "4"),
    t2 = await bad.text();
  assert.equal(bad.status, 502);
  assert(!t2.includes("SECRET"));
  assert(!logs.join().includes("SECRET"));
  status = 429;
  assert.equal((await call("http://site.test", "5")).status, 429);
  status = 200;
  let last = 0;
  for (let i = 0; i < 5; i++) last = (await call("http://site.test", "6")).status;
  assert.equal(last, 429);
  console.log("route ok; prompt", prompt.length, "characters");
})();
