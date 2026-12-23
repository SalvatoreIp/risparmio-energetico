// 23/12/2026: robot che il 20-21/12 ha aperto 27 pagine da 27 indirizzi diversi fingendosi Chrome 156 su Linux.
const BLOCCATO = /X11; Linux x86_64\) AppleWebKit\/537\.36 \(KHTML, like Gecko\) Chrome\/156\.0\.0\.0 Safari\/537\.36$/;
// Stessa famiglia con altra versione: non si blocca (puo' essere una persona), si annota solo la rete.
const SIMILE = /X11; Linux x86_64\).* Chrome\/\d+\.0\.0\.0 Safari\/537\.36$/;
const MOTORI = [15169, 8075]; // Google e Microsoft (Bing): mai bloccare

export async function onRequest({ request, next, waitUntil }) {
  const url = new URL(request.url);
  // Rinvio permanente da www.guida-energia.com a guida-energia.com:
  // senza questo Google vede due copie dello stesso sito.
  if (url.hostname === "www.guida-energia.com") {
    url.hostname = "guida-energia.com";
    return Response.redirect(url.toString(), 301);
  }
  const ua = request.headers.get("User-Agent") || "";
  if (SIMILE.test(ua) && !/\.\w{2,5}$/.test(url.pathname)) {
    const cf = request.cf || {};
    const blocca = BLOCCATO.test(ua) && !MOTORI.includes(cf.asn);
    // Registro: rete e paese, mai l'indirizzo IP
    waitUntil(fetch("https://vai.guida-energia.com/robot", {
      method: "POST",
      body: JSON.stringify({ p: url.pathname, rete: cf.asOrganization, asn: cf.asn, paese: cf.country, ua, bloccato: blocca }),
    }).catch(() => {}));
    if (blocca) return new Response("Accesso automatico non consentito. Se sei una persona, aggiorna il browser.", {
      status: 403, headers: { "Content-Type": "text/plain; charset=utf-8", "Cache-Control": "no-store" } });
  }
  return next();
}
