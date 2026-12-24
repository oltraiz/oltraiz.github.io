// 共通の動き（ヘッダー・フッターは build.py が各ページに静的に埋め込む）
const $ = (s) => document.querySelector(s);

// ファイルを直接開く場合、ブラウザーはフォルダー内の index.html を自動表示しない。
if (location.protocol === "file:") {
  const root = new URL("../../", document.currentScript.src);
  for (const link of document.querySelectorAll("a[href]")) {
    const href = link.getAttribute("href");
    if (href.startsWith("#")) continue;
    const target = new URL(
      href.replace(/^\/(?!\/)/, ""),
      href.startsWith("/") ? root : location.href,
    );
    if (target.protocol !== "file:") continue;
    if (target.pathname.endsWith("/")) target.pathname += "index.html";
    link.href = target.href;
  }
}

$("#menuBtn").onclick = () => {
  const open = $("#nav").classList.toggle("open");
  $("#menuBtn").setAttribute("aria-expanded", open);
};

// トップの見出し：スクロール量を CSS 変数に渡し、行ごとに速さを変えて右→左へ流す
const hero = $("#hero");
if (hero && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
  let ticking = false;
  addEventListener(
    "scroll",
    () => {
      if (ticking) return;
      ticking = true;
      requestAnimationFrame(() => {
        hero.style.setProperty("--sx", Math.min(scrollY, hero.offsetHeight));
        ticking = false;
      });
    },
    { passive: true },
  );
}

// お問い合わせフォーム
const form = $("#contactForm");
if (form) {
  const type = location.hash.slice(1);
  if (type) {
    const r = document.getElementById(`t-${type}`);
    if (r) r.checked = true;
  }
  $("#f-agree").addEventListener("change", (e) => {
    $("#f-submit").disabled = !e.target.checked;
  });
}
