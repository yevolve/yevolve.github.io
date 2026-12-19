/*
 * Cookie consent for Google Analytics on yevolve.github.io.
 *
 * Nothing is loaded from Google until the visitor taps "Allow". The choice is
 * kept in localStorage ("yv-consent": "granted" or "denied"). A "Cookie
 * settings" link is added to the page footer so the choice can be changed.
 * Texts follow the page language (<html lang>), English by default.
 */
(function () {
  var TAG_ID = "GTM-PKCQWXW9";
  var KEY = "yv-consent";
  var TEXTS = {
    en: ["We'd like to count visits with Google Analytics, which uses cookies. Nothing is sent unless you allow it.", "Allow", "Decline", "Cookie settings"],
    ru: ["Мы хотим считать посещения с помощью Google Analytics, она использует cookies. Ничего не отправляется, пока вы не разрешите.", "Разрешить", "Отказаться", "Настройки cookies"],
    es: ["Queremos contar las visitas con Google Analytics, que usa cookies. No se envía nada si no lo permites.", "Permitir", "Rechazar", "Configuración de cookies"],
    pt: ["Queremos contar as visitas com o Google Analytics, que usa cookies. Nada é enviado se você não permitir.", "Permitir", "Recusar", "Configurações de cookies"],
    de: ["Wir möchten Besuche mit Google Analytics zählen, das Cookies verwendet. Ohne deine Erlaubnis wird nichts gesendet.", "Erlauben", "Ablehnen", "Cookie-Einstellungen"],
    fr: ["Nous aimerions compter les visites avec Google Analytics, qui utilise des cookies. Rien n'est envoyé sans ton accord.", "Autoriser", "Refuser", "Paramètres des cookies"],
    ja: ["Google アナリティクス（Cookie を使用）で訪問数を数えたいと考えています。許可しない限り何も送信されません。", "許可する", "拒否する", "Cookie の設定"],
    zh: ["我们希望使用 Google Analytics（会使用 Cookie）统计访问量。未经你允许，不会发送任何数据。", "允许", "拒绝", "Cookie 设置"],
    hi: ["हम Google Analytics से विज़िट गिनना चाहते हैं, जो कुकीज़ का उपयोग करता है। आपकी अनुमति के बिना कुछ भी नहीं भेजा जाता।", "अनुमति दें", "अस्वीकार करें", "कुकी सेटिंग"],
    ar: ["نود إحصاء الزيارات باستخدام Google Analytics الذي يستخدم ملفات تعريف الارتباط. لا يُرسل أي شيء ما لم تسمح بذلك.", "السماح", "الرفض", "إعدادات ملفات تعريف الارتباط"]
  };

  function texts() {
    var lang = (document.documentElement.lang || "en").slice(0, 2).toLowerCase();
    return TEXTS[lang] || TEXTS.en;
  }

  function readChoice() {
    try { return localStorage.getItem(KEY); } catch (error) { return null; }
  }

  function saveChoice(value) {
    try { localStorage.setItem(KEY, value); } catch (error) { /* private mode: ask again next time */ }
  }

  function loadAnalytics() {
    if (window.yvAnalyticsLoaded) return;
    window.yvAnalyticsLoaded = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag("js", new Date());
    var script = document.createElement("script");
    script.async = true;
    script.src = "https://www.googletagmanager.com/gtm.js?id=" + TAG_ID;
    document.head.appendChild(script);
  }

  // After "Decline" the Analytics cookies from an earlier "Allow" are removed.
  function removeAnalyticsCookies() {
    document.cookie.split(";").forEach(function (cookie) {
      var name = cookie.split("=")[0].trim();
      if (name.indexOf("_ga") === 0) {
        document.cookie = name + "=; Max-Age=0; path=/";
        document.cookie = name + "=; Max-Age=0; path=/; domain=." + location.hostname;
      }
    });
  }

  function addStyle() {
    if (document.getElementById("yv-consent-style")) return;
    var style = document.createElement("style");
    style.id = "yv-consent-style";
    style.textContent =
      ".yv-consent{position:fixed;left:12px;right:12px;bottom:12px;z-index:1000;max-width:720px;margin:0 auto;" +
      "display:flex;flex-wrap:wrap;align-items:center;gap:12px 16px;padding:16px 18px;border-radius:16px;" +
      "background:#16141A;color:#F4F2F7;font:15px/1.45 system-ui,-apple-system,'Segoe UI',Roboto,Arial,sans-serif;" +
      "box-shadow:0 8px 30px rgba(0,0,0,.25)}" +
      ".yv-consent p{margin:0;flex:1 1 260px}" +
      ".yv-consent div{display:flex;gap:10px}" +
      ".yv-consent button{min-height:44px;padding:0 18px;border-radius:999px;font:600 15px/1 inherit;cursor:pointer;" +
      "border:2px solid #F4F2F7;background:transparent;color:#F4F2F7}" +
      ".yv-consent button.yes{background:#F4F2F7;color:#16141A}" +
      ".yv-consent button:focus-visible{outline:3px solid #FF4D2E;outline-offset:2px}" +
      ".yv-cookie-link{background:none;border:0;padding:0;font:inherit;color:inherit;text-decoration:underline;" +
      "text-underline-offset:3px;cursor:pointer}";
    document.head.appendChild(style);
  }

  function showBanner() {
    if (document.querySelector(".yv-consent")) return;
    addStyle();
    var words = texts();
    var banner = document.createElement("div");
    banner.className = "yv-consent";
    banner.setAttribute("role", "region");
    banner.setAttribute("aria-label", words[3]);
    var message = document.createElement("p");
    message.textContent = words[0];
    var buttons = document.createElement("div");
    var allow = document.createElement("button");
    allow.className = "yes";
    allow.textContent = words[1];
    var decline = document.createElement("button");
    decline.textContent = words[2];
    allow.onclick = function () { saveChoice("granted"); banner.remove(); loadAnalytics(); };
    decline.onclick = function () { saveChoice("denied"); banner.remove(); removeAnalyticsCookies(); };
    buttons.appendChild(allow);
    buttons.appendChild(decline);
    banner.appendChild(message);
    banner.appendChild(buttons);
    document.body.appendChild(banner);
  }

  function addSettingsLink() {
    var footer = document.querySelector("footer .wrap") || document.querySelector("footer");
    if (!footer) return;
    addStyle();
    var link = document.createElement("button");
    link.type = "button";
    link.className = "yv-cookie-link";
    link.textContent = texts()[3];
    link.onclick = showBanner;
    footer.appendChild(link);
  }

  function start() {
    var choice = readChoice();
    if (choice === "granted") loadAnalytics();
    else if (choice !== "denied") showBanner();
    addSettingsLink();
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
})();
