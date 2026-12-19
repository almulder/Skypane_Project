// Skypane Voice: the GitHub Pages setup wizard test (a29 spike, docs/PLAN-echomuse-download.md).
// Reads Voice's address and a one-time setup code from the page's fragment (never sent to GitHub), clears it,
// lists the Dot over WebUSB, and asks Voice (on the local network) for one wizard address with Chrome's
// local-network access (targetAddressSpace). Nothing is written to the Dot or to Voice.
(() => {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const log = [];
  const note = (line) => { log.push(line); $("wt-report").textContent = log.join("\n"); };

  // ---- the fragment: #voice=http://10.1.10.230:8772&code=...&back=http://10.1.10.230:8770
  const frag = new URLSearchParams(location.hash.slice(1));
  history.replaceState(null, "", location.pathname);  // the code and the address leave the address bar at once
  const lanUrl = (raw, port) => {
    try {
      const u = new URL(raw || "");
      const ip = u.hostname.split(".").map(Number);
      const lan = ip.length === 4 && ip.every((n) => n >= 0 && n <= 255) &&
        (ip[0] === 10 || (ip[0] === 172 && ip[1] >= 16 && ip[1] <= 31) || (ip[0] === 192 && ip[1] === 168));
      if (u.protocol !== "http:" || !lan || (port && u.port !== port) || u.pathname !== "/" || u.search || u.username) return null;
      return u.origin;
    } catch (e) { return null; }
  };
  const voice = lanUrl(frag.get("voice"), "8772");
  const back = lanUrl(frag.get("back"), "");
  let code = (frag.get("code") || "").replace(/[^A-Za-z0-9_-]/g, "").slice(0, 64);
  $("wt-voice").textContent = voice || "not given (open this page from Voice's Add-ons page)";
  if (back) { $("wt-back").href = back; $("wt-back").hidden = false; }

  // ---- 1. the browser
  const m = navigator.userAgent.match(/Chrom(?:e|ium)\/(\d+)/), chrome = m ? Number(m[1]) : 0;
  const checks = [
    ["Secure page (needed for USB)", window.isSecureContext],
    ["WebUSB (find the Dot)", "usb" in navigator],
    ["Web Serial (the Dot's console, wizard step 7)", "serial" in navigator],
    [chrome ? `Chrome or Edge ${chrome} (local network access needs 142 or newer)` : "Chrome or Edge", chrome >= 142 ? true : chrome ? "maybe" : false],
  ];
  for (const [label, ok] of checks) {
    const li = document.createElement("li"), s = document.createElement("span");
    s.className = ok === true ? "wt-yes" : ok === "maybe" ? "wt-maybe" : "wt-no";
    s.textContent = ok === true ? "yes" : ok === "maybe" ? "older" : "no";
    li.append(s, " " + label);
    $("wt-browser").append(li);
    note(`browser: ${label}: ${s.textContent}`);
  }
  note(`user agent: ${navigator.userAgent}`);

  // ---- 2. USB
  const AMAZON = 0x1949, GOOGLE = 0x18d1;
  const hex = (n) => "0x" + n.toString(16).padStart(4, "0");
  const adbInterface = (d) => {
    for (const cfg of d.configurations || []) for (const i of cfg.interfaces) for (const a of i.alternates) {
      if (a.interfaceClass === 0xff && a.interfaceSubclass === 0x42 && a.interfaceProtocol === 0x01) return true;
    }
    return false;
  };
  async function listUsb() {
    const devs = await navigator.usb.getDevices();
    $("wt-devices").replaceChildren(...devs.map((d) => {
      const li = document.createElement("li");
      const adb = adbInterface(d);
      li.textContent = `${d.manufacturerName || "?"} ${d.productName || "?"} (${hex(d.vendorId)}:${hex(d.productId)}) · ` +
        (adb ? "adb interface found" : "no adb interface") + (d.vendorId === AMAZON ? " · Amazon" : "");
      note(`usb: ${li.textContent}`);
      return li;
    }));
    if (!devs.length) note("usb: no device allowed yet");
  }
  async function pick(filters) {
    if (!("usb" in navigator)) { note("usb: this browser has no WebUSB"); return; }
    try { await navigator.usb.requestDevice({ filters }); }
    catch (e) { note(`usb: ${e.name}: ${e.message}`); }
    await listUsb();
  }
  $("wt-usb").addEventListener("click", () => pick([{ vendorId: AMAZON }, { vendorId: GOOGLE }]));
  $("wt-usb-any").addEventListener("click", () => pick([]));
  if ("usb" in navigator) listUsb();

  // ---- 3. Voice on the local network
  const lnaFetch = (url, opts) => fetch(url, { ...opts, mode: "cors", credentials: "omit", cache: "no-store",
    referrerPolicy: "no-referrer", targetAddressSpace: "local" });
  let token = "";
  // The setup code is exchanged as soon as the page opens (it lives 10 minutes and works once), so the time spent on
  // the browser checks, plugging the Dot in and the USB picker never makes it expire. If the browser blocks that
  // first request (no local network permission yet), the code wasn't used, and the button below tries again.
  async function exchange() {
    if (token) return;
    if (!code) throw new Error("The setup code was used or is missing. Start the test again from Voice.");
    const r = await lnaFetch(voice + "/_wizard", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ code }) });
    code = "";  // Voice saw it: used, whatever the answer
    const d = await r.json().catch(() => ({}));
    if (!r.ok || !d.token) throw new Error(`Voice refused the setup code (${r.status}): ${d.error || "no answer"}`);
    token = d.token;  // kept in this tab's memory only
    note("voice: setup code accepted, wizard token received");
  }
  const blockedText = (err) => err instanceof TypeError
    ? "The browser blocked the request (no local network permission, or mixed content isn't allowed for this address).\n" + err.message
    : err.message;
  if (voice && code) {
    exchange().then(() => { $("wt-voice-state").textContent = " · connected"; })
      .catch((err) => { note(`voice: on opening: ${err instanceof TypeError ? "blocked by the browser: " : ""}${err.message}`); });
  }
  $("wt-ask").addEventListener("click", async (e) => {
    const b = e.currentTarget, out = $("wt-answer");
    if (!voice) { note("voice: no address; open this page from Voice"); return; }
    b.disabled = true; out.hidden = false; out.textContent = "Asking Voice…";
    try {
      await exchange();
      const r = await lnaFetch(voice + "/api/provision/controller_endpoints", { headers: { Authorization: "Bearer " + token } });
      const text = await r.text();
      out.textContent = `HTTP ${r.status}\n${text.slice(0, 2000)}`;
      note(`voice: GET /api/provision/controller_endpoints -> ${r.status} ${r.ok ? "(works from GitHub Pages)" : ""}`);
    } catch (err) {
      out.textContent = blockedText(err);
      note(`voice: ${err instanceof TypeError ? "blocked by the browser: " : ""}${err.message}`);
    } finally { b.disabled = false; }
  });
  $("wt-copy").addEventListener("click", async () => {
    try { await navigator.clipboard.writeText(log.join("\n")); $("wt-copy").textContent = "Copied"; }
    catch (e) { $("wt-copy").textContent = "Select the text above and copy it"; }
  });
})();
