"use strict";
/* Regression scan (2.1.0, after the Gemini watchdog diagnosis): LegacyOS
   reached ready with localStorage denied, but the file save was only
   mirrored to localStorage and re-read from there, so in the embedded
   about:blank document (WebView2 html=, SecurityError) the file save was
   silently dropped (theme/plays back to defaults) and a later save could
   overwrite real progress. There was also no watchdog, ready was marked
   before bind/render, and localStorage.removeItem was unguarded.
   This harness runs the real index.html scripts (desktop flag on)
   against a minimal DOM with:
   1. localStorage denied + file save -> ready, file save applied,
      stale banner removed, watchdog silent, save reaches the bridge.
   2. localStorage working -> device save restored, ready.
   3. malformed save shapes -> ready.
   4. real init error -> immediate Hebrew diagnostic, stage + reason.
   5. save never loads -> watchdog Hebrew diagnostic with stage.
   Run: node tests/test_init_ready.js */
const assert = require("assert");
const fs = require("fs");
const vm = require("vm");

const html = fs.readFileSync(__dirname + "/../index.html", "utf8")
  .replace("/*__CT_DESKTOP__*/false", "/*__CT_DESKTOP__*/true");
const scripts = [...html.matchAll(/<script([^>]*)>([\s\S]*?)<\/script>/g)]
  .map(m => m[2]).filter(s => s.trim());
assert(scripts.length >= 3, "expected bootstrap + bridge + app scripts");

function makeEl(id) {
  const el = { id: id || "", children: [], style: {}, dataset: {}, value: "",
    checked: false, disabled: false, textContent: "", className: "", type: "",
    href: "", content: "",
    classList: { _s: new Set(), add(c) { this._s.add(c); },
      remove(c) { this._s.delete(c); },
      toggle(c, f) { f ? this._s.add(c) : this._s.delete(c); },
      contains(c) { return this._s.has(c); } },
    setAttribute(k, v) { this[k] = v; }, getAttribute(k) { return this[k]; },
    addEventListener(ev, fn) { (this._ev = this._ev || {})[ev] = fn; },
    appendChild(c) { this.children.push(c); return c; },
    append(...cs) { this.children.push(...cs); },
    remove() { this.removed = true; },
    querySelectorAll() { return []; }, querySelector() { return null; },
    closest() { return null; }, click() {}, showModal() {}, close() {},
    reset() {} };
  let _html = "";
  Object.defineProperty(el, "innerHTML",
    { get() { return _html; }, set(v) { _html = String(v); } });
  return el;
}

async function run(opts) {
  const els = {}, timers = [], docEv = {}, savePayloads = [];
  const document = { body: makeEl("body"), documentElement: makeEl("html"),
    head: makeEl("head"), hidden: false,
    createElement() { return makeEl(""); },
    querySelectorAll() { return []; },
    querySelector() { return makeEl("meta"); },
    addEventListener(ev, fn) { (docEv[ev] = docEv[ev] || []).push(fn); } };
  document.getElementById = id => {
    if (id === "ct-error")
      return document.body.children.find(c => c.id === "ct-error" && !c.removed) || null;
    if (opts.missing && opts.missing.includes(id)) return null;
    return els[id] || (els[id] = makeEl(id));
  };
  const denied = () => { throw new Error(
    "SecurityError: Failed to read the 'localStorage' property from 'Window': " +
    "Access is denied for this document"); };
  const storage = opts.throwingStorage
    ? { get length() { denied(); }, key: denied, getItem: denied,
        setItem: denied, removeItem: denied }
    : { _m: Object.assign({}, opts.seedStorage || {}),
        get length() { return Object.keys(this._m).length; },
        key(i) { return Object.keys(this._m)[i]; },
        getItem(k) { return k in this._m ? this._m[k] : null; },
        setItem(k, v) { this._m[k] = String(v); },
        removeItem(k) { delete this._m[k]; } };
  const sandbox = { console, document, localStorage: storage,
    sessionStorage: storage, navigator: { onLine: false },
    location: { protocol: "about:", hostname: "", search: "",
      origin: "null", pathname: "/", reload() {} },
    performance: { now: () => 99999 }, URL, URLSearchParams, Blob,
    getComputedStyle: () => ({ getPropertyValue: () => " #000 " }),
    indexedDB: { open() { throw new Error("SecurityError: indexedDB denied"); } },
    setTimeout: (fn, ms) => { timers.push({ fn, ms }); return timers.length; },
    clearTimeout() {},
    setInterval: (fn, ms) => { timers.push({ fn, ms }); return 99; },
    clearInterval() {}, confirm: () => true,
    fetch: () => Promise.reject(new Error("no network in test")),
    pywebview: { api: {
      load_save: opts.hangSave
        ? () => new Promise(() => {})
        : async () => ({ ok: true, data: opts.saveData || {} }),
      save_save: async p => { savePayloads.push(p); return { ok: true }; },
      open_external: async () => ({ ok: true }) } } };
  sandbox.window = sandbox; sandbox.globalThis = sandbox;
  sandbox.addEventListener = () => {};
  vm.createContext(sandbox);
  scripts.forEach((s, i) => {
    vm.runInContext(s, sandbox);
    if (i === 0 && opts.staleBanner) sandbox.__ctShowError("באנר ישן");
  });
  for (const fn of docEv.DOMContentLoaded || []) {
    const r = fn(); if (r && r.catch) r.catch(() => {});
  }
  for (let i = 0; i < 8; i++) await new Promise(r => setImmediate(r));
  const banner = () => document.body.children
    .find(c => c.id === "ct-error" && !c.removed) || null;
  const bannerText = () => { const b = banner();
    return b ? b.children.map(c => c.textContent).join(" ") : ""; };
  const fireWatchdog = () => timers.filter(t => t.ms === 8000).forEach(t => t.fn());
  return { sandbox, els, banner, bannerText, fireWatchdog, savePayloads };
}

const FILE_SAVE = { "legacyos-v10": {
  settings: { theme: "amber", volume: 55, muted: true, backend: "dosbox",
    aspect: "4/3", render: "pixelated", cycles: "auto", mouse: "off" },
  meta: { "builtin-bubble": { favorite: true, plays: 7, lastPlayed: 1767225600000 } },
  _savedAt: 1767225600000 } };

(async () => {
  // 1. localStorage denied (the Windows EXE case): file save must be
  //    applied to state, init reaches ready, stale banner removed,
  //    watchdog must not fire afterwards, saves reach the file bridge.
  {
    const r = await run({ throwingStorage: true, staleBanner: true,
      saveData: FILE_SAVE });
    assert.strictEqual(r.sandbox.__CT_STAGE__, "ready", "stage must reach ready");
    assert.strictEqual(r.sandbox.__CT_APP_STARTED__, true);
    assert.strictEqual(r.els["theme-select"].value, "amber",
      "file-save theme applied despite denied localStorage");
    assert(r.els["stats-text"].textContent.includes("שוחקו: 7"),
      "file-save plays applied: " + r.els["stats-text"].textContent);
    assert.strictEqual(r.banner(), null, "ready removes stale banner");
    r.fireWatchdog();
    assert.strictEqual(r.banner(), null, "watchdog must not fire after ready");
    r.els["theme-select"]._ev.change({ target: { value: "neon" } });
    await new Promise(res => setImmediate(res));
    assert(r.savePayloads.length >= 1, "theme change saved to file bridge");
    const payload = JSON.parse(r.savePayloads[r.savePayloads.length - 1]);
    assert.strictEqual(payload.data["legacyos-v10"].settings.theme, "neon");
    assert.strictEqual(
      payload.data["legacyos-v10"].meta["builtin-bubble"].plays, 7,
      "real progress not overwritten by defaults");
    console.log("PASS denied localStorage: file save applied, ready, watchdog silent");
  }

  // 2. localStorage working: device save restored, ready, no banner.
  {
    const r = await run({ throwingStorage: false, saveData: {},
      seedStorage: { "legacyos-v10": JSON.stringify(FILE_SAVE["legacyos-v10"]) } });
    assert.strictEqual(r.sandbox.__CT_STAGE__, "ready");
    assert.strictEqual(r.els["theme-select"].value, "amber");
    r.fireWatchdog();
    assert.strictEqual(r.banner(), null);
    console.log("PASS working localStorage: device save restored, ready");
  }

  // 3. Malformed save shapes must not kill init either.
  {
    const r = await run({ throwingStorage: true,
      saveData: { "legacyos-v10": { settings: "junk", meta: "junk",
        _savedAt: 1767225600000 } } });
    assert.strictEqual(r.sandbox.__CT_STAGE__, "ready",
      "malformed save still reaches ready");
    r.fireWatchdog();
    assert.strictEqual(r.banner(), null);
    console.log("PASS malformed save shapes: init still reaches ready");
  }

  // 4. Real init error: Hebrew diagnostic immediately (before watchdog),
  //    carrying version, stage and the actual reason.
  {
    const r = await run({ throwingStorage: true,
      missing: ["theme-select"], saveData: FILE_SAVE });
    assert.strictEqual(r.sandbox.__CT_APP_STARTED__, false);
    const text = r.bannerText();
    assert(text.includes("שגיאת אתחול"), "init error labelled: " + text);
    assert(text.includes("שלב: save-loaded"), "stage shown: " + text);
    assert(text.includes("גרסה 2.1.1"), "version shown: " + text);
    assert(/value|Cannot set/.test(text), "real reason shown: " + text);
    console.log("PASS real init error: immediate Hebrew diagnostic with stage + reason");
  }

  // 5. Save never loads: watchdog shows a Hebrew diagnostic with stage.
  {
    const r = await run({ throwingStorage: true, hangSave: true });
    assert.strictEqual(r.sandbox.__CT_APP_STARTED__, false);
    assert.strictEqual(r.banner(), null, "no banner before watchdog");
    r.fireWatchdog();
    const text = r.bannerText();
    assert(text.includes("לא סיימה להיטען"), "watchdog diagnostic: " + text);
    assert(text.includes("שלב: app-start"), "stage shown: " + text);
    console.log("PASS hung save: watchdog Hebrew diagnostic with stage");
  }

  console.log("ALL_INIT_READY_TESTS_PASS");
})().catch(e => { console.error(e); process.exit(1); });
