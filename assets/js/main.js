/* 妈妈的生日信 · 交互脚本（零依赖） */
(function () {
  "use strict";

  const CONFIG = window.BIRTHDAY_CONFIG || {};
  const $ = (selector, root) => (root || document).querySelector(selector);
  const $$ = (selector, root) => Array.from((root || document).querySelectorAll(selector));
  const reducedMotionQuery = window.matchMedia("(prefers-reduced-motion: reduce)");
  let reduceMotion = reducedMotionQuery.matches;

  if (reducedMotionQuery.addEventListener) {
    reducedMotionQuery.addEventListener("change", (event) => {
      reduceMotion = event.matches;
    });
  }

  /* ---------- 文案绑定 ---------- */

  function getValue(path) {
    return path.split(".").reduce((value, key) => (value == null ? value : value[key]), CONFIG);
  }

  function interpolate(value) {
    const site = CONFIG.site || {};
    return String(value == null ? "" : value).replace(/\{(\w+)\}/g, (match, key) => {
      return Object.prototype.hasOwnProperty.call(site, key) ? String(site[key]) : match;
    });
  }

  function setText(element, value, breakLines) {
    const text = interpolate(value);
    element.textContent = "";
    const parts = breakLines ? text.split("\n") : [text];
    parts.forEach((part, index) => {
      if (index > 0) element.appendChild(document.createElement("br"));
      element.appendChild(document.createTextNode(part));
    });
  }

  function bindContent() {
    $$("[data-bind]").forEach((element) => {
      const key = element.getAttribute("data-bind");
      let value;
      if (key === "envelopeTo") {
        value = "TO · " + ((CONFIG.site && CONFIG.site.momName) || "");
      } else {
        value = getValue(key);
      }
      if (value === undefined || value === null) return;
      setText(element, value, element.getAttribute("data-break") === "true");
    });

    if (CONFIG.site) {
      if (CONFIG.site.title) document.title = interpolate(CONFIG.site.title);
      const description = interpolate(CONFIG.site.description || "");
      if (description) {
        const metaDescription = $('meta[name="description"]');
        const ogDescription = $('meta[property="og:description"]');
        if (metaDescription) metaDescription.setAttribute("content", description);
        if (ogDescription) ogDescription.setAttribute("content", description);
      }
      const ogTitle = $('meta[property="og:title"]');
      if (ogTitle) ogTitle.setAttribute("content", document.title);
    }
  }

  /* ---------- 动态内容 ---------- */

  function renderLetter() {
    const host = $("#letterParagraphs");
    if (!host) return;
    host.textContent = "";
    ((CONFIG.letter && CONFIG.letter.paragraphs) || []).forEach((paragraph) => {
      const element = document.createElement("p");
      element.textContent = interpolate(paragraph);
      host.appendChild(element);
    });
  }

  function renderMemories() {
    const host = $("#galleryTrack");
    const template = $("#memoryTemplate");
    const gallery = $(".gallery");
    if (!host || !template || !gallery) return;

    const items = (CONFIG.memories && CONFIG.memories.items) || [];
    host.textContent = "";
    items.forEach((item, index) => {
      const fragment = template.content.cloneNode(true);
      const image = $("img", fragment);
      image.src = item.src || "";
      image.alt = interpolate(item.alt || item.caption || "");
      if (index > 1) image.setAttribute("loading", "lazy");
      $(".memory-card__caption", fragment).textContent = interpolate(item.caption || "");
      $(".memory-card__note", fragment).textContent = interpolate(item.note || "");
      host.appendChild(fragment);
    });

    if (!items.length) {
      gallery.hidden = true;
      return;
    }
    host.style.setProperty("--gallery-cols", String(Math.max(1, Math.min(4, items.length))));
    gallery.classList.add("reveal");
    gallery.style.setProperty("--reveal-delay", "80ms");
  }

  function renderWishes() {
    const host = $("#wishGrid");
    const template = $("#wishTemplate");
    if (!host || !template) return;

    const items = (CONFIG.wishes && CONFIG.wishes.items) || [];
    host.textContent = "";
    items.forEach((item, index) => {
      const fragment = template.content.cloneNode(true);
      const card = $(".wish-card", fragment);
      const front = $(".wish-card__front", fragment);
      const back = $(".wish-card__back", fragment);
      const number = String(index + 1).padStart(2, "0");

      card.dataset.tone = item.tone || "rose";
      $(".wish-card__no", fragment).textContent = "NO. " + number;
      $(".wish-card__title", fragment).textContent = interpolate(item.title || "");
      $(".wish-card__en", fragment).textContent = interpolate(item.en || "");
      $(".wish-card__back-title", fragment).textContent = interpolate(item.title || "");
      $(".wish-card__text", fragment).textContent = interpolate(item.text || "");
      card.setAttribute("aria-label", "翻开写着“" + interpolate(item.title || "祝福") + "”的花笺");
      card.setAttribute("aria-pressed", "false");
      front.setAttribute("aria-hidden", "false");
      back.setAttribute("aria-hidden", "true");

      card.addEventListener("click", () => {
        const willOpen = card.getAttribute("aria-pressed") !== "true";
        card.setAttribute("aria-pressed", String(willOpen));
        front.setAttribute("aria-hidden", String(willOpen));
        back.setAttribute("aria-hidden", String(!willOpen));
        card.setAttribute(
          "aria-label",
          (willOpen ? "合上写着“" : "翻开写着“") + interpolate(item.title || "祝福") + "”的花笺"
        );
      });

      host.appendChild(fragment);
    });

    if (!items.length) {
      host.hidden = true;
    } else {
      host.classList.add("reveal");
      host.style.setProperty("--reveal-delay", "80ms");
    }
  }

  function renderPromises() {
    const host = $("#promiseGrid");
    const template = $("#promiseTemplate");
    if (!host || !template) return;

    const items = (CONFIG.promises && CONFIG.promises.items) || [];
    const stampText = interpolate((CONFIG.promises && CONFIG.promises.stamp) || "收下啦");
    host.textContent = "";
    items.forEach((item, index) => {
      const fragment = template.content.cloneNode(true);
      const card = $(".promise-card", fragment);
      const title = interpolate(item.title || "");
      const titleFlat = title.replace(/\s*\n\s*/g, "");
      const text = interpolate(item.text || "");

      $(".promise-card__no", fragment).textContent = "NO. " + String(index + 1).padStart(2, "0");
      setText($(".promise-card__title", fragment), title, true);
      $(".promise-card__text", fragment).textContent = text;
      $(".promise-card__expiry", fragment).textContent = interpolate(item.expiry || "永久有效");
      $(".promise-card__stamp", fragment).textContent = stampText;
      card.setAttribute("aria-pressed", "false");
      card.setAttribute("aria-label", "收下这份承诺：" + titleFlat + "。" + text);

      card.addEventListener("click", () => {
        const accepted = card.getAttribute("aria-pressed") !== "true";
        card.setAttribute("aria-pressed", String(accepted));
        card.setAttribute(
          "aria-label",
          accepted
            ? "已收下这份承诺：" + titleFlat + "。再点一下可以放回。"
            : "收下这份承诺：" + titleFlat + "。" + text
        );
      });

      host.appendChild(fragment);
    });

    if (!items.length) {
      host.hidden = true;
    } else {
      host.classList.add("reveal");
      host.style.setProperty("--reveal-delay", "80ms");
    }
  }

  /* ---------- 提示条 ---------- */

  const toastElement = $("#toast");
  let toastTimer = 0;

  function showToast(message, duration) {
    if (!toastElement) return;
    window.clearTimeout(toastTimer);
    toastElement.textContent = message;
    toastElement.classList.add("is-visible");
    toastTimer = window.setTimeout(() => {
      toastElement.classList.remove("is-visible");
    }, duration || 2800);
  }

  /* ---------- 花瓣 ---------- */

  const petalLayer = $("#petalLayer");
  const PETAL_COLORS = ["#dca39a", "#edc9bb", "#bc756a", "#edcf9f", "#a64a45", "#d4b59e", "#9aa887", "#fff1dc"];
  const PETAL_RADII = ["72% 28% 68% 32% / 64% 38% 62% 36%", "50%", "58% 42% 58% 42% / 44% 56% 44% 56%", "50% 50% 50% 50% / 70% 70% 30% 30%"];
  const randomBetween = (minimum, maximum) => minimum + Math.random() * (maximum - minimum);

  function createPetal(sizeMinimum, sizeMaximum) {
    const petal = document.createElement("span");
    petal.className = "petal";
    const width = randomBetween(sizeMinimum, sizeMaximum);
    const height = width * randomBetween(0.72, 1.4);
    petal.style.width = width.toFixed(1) + "px";
    petal.style.height = height.toFixed(1) + "px";
    petal.style.background = PETAL_COLORS[Math.floor(Math.random() * PETAL_COLORS.length)];
    petal.style.borderRadius = PETAL_RADII[Math.floor(Math.random() * PETAL_RADII.length)];
    return petal;
  }

  function removeAfterAnimation(element, duration, delay) {
    window.setTimeout(() => {
      if (element.parentNode) element.parentNode.removeChild(element);
    }, duration + delay + 160);
  }

  function spawnFallingPetals(count, initialDelay) {
    if (!petalLayer || reduceMotion || typeof Element.prototype.animate !== "function") return;
    const viewportWidth = window.innerWidth;
    const viewportHeight = window.innerHeight;
    const baseDelay = initialDelay || 0;

    for (let index = 0; index < count; index += 1) {
      const petal = createPetal(8, 17);
      petalLayer.appendChild(petal);
      const startX = randomBetween(-30, viewportWidth + 20);
      const drift = randomBetween(-110, 110);
      const endX = Math.max(-60, Math.min(viewportWidth + 60, startX + drift));
      const duration = randomBetween(3600, 5600);
      const delay = baseDelay + randomBetween(0, 1000);
      const spin = randomBetween(300, 900) * (Math.random() > 0.5 ? 1 : -1);

      petal.animate(
        [
          { transform: "translate3d(" + startX + "px, -40px, 0) rotate(0deg)", opacity: 0 },
          { opacity: 0.9, offset: 0.08 },
          { opacity: 0.9, offset: 0.86 },
          { transform: "translate3d(" + endX + "px, " + (viewportHeight + 50) + "px, 0) rotate(" + spin + "deg)", opacity: 0 }
        ],
        { duration: duration, delay: delay, easing: "cubic-bezier(0.22, 0.55, 0.36, 1)", fill: "both" }
      );
      removeAfterAnimation(petal, duration, delay);
    }
  }

  function spawnPetalBurst(anchor) {
    if (!petalLayer || !anchor || reduceMotion || typeof Element.prototype.animate !== "function") return;
    const rect = anchor.getBoundingClientRect();
    const originX = rect.left + rect.width / 2;
    const originY = rect.top + rect.height * 0.34;

    for (let index = 0; index < 42; index += 1) {
      const petal = createPetal(6, 14);
      petalLayer.appendChild(petal);
      const angle = randomBetween(-Math.PI * 0.94, -Math.PI * 0.06);
      const speed = randomBetween(150, 360) * (window.innerWidth < 600 ? 0.8 : 1);
      const travelX = Math.cos(angle) * speed * 1.35;
      const travelY = Math.sin(angle) * speed;
      const fall = randomBetween(280, 520);
      const duration = randomBetween(1900, 2900);
      const delay = randomBetween(0, 110);
      const spin = randomBetween(240, 760) * (Math.random() > 0.5 ? 1 : -1);

      petal.animate(
        [
          { transform: "translate3d(" + originX + "px, " + originY + "px, 0) rotate(0deg) scale(0.6)", opacity: 1 },
          {
            transform: "translate3d(" + (originX + travelX * 0.72) + "px, " + (originY + travelY * 0.72 - 40) + "px, 0) rotate(" + (spin * 0.55) + "deg) scale(1)",
            opacity: 1,
            offset: 0.42
          },
          {
            transform: "translate3d(" + (originX + travelX) + "px, " + (originY + travelY + fall) + "px, 0) rotate(" + spin + "deg) scale(0.86)",
            opacity: 0
          }
        ],
        { duration: duration, delay: delay, easing: "cubic-bezier(0.16, 0.64, 0.3, 1)", fill: "both" }
      );
      removeAfterAnimation(petal, duration, delay);
    }
  }

  /* ---------- 音乐盒 ---------- */

  const soundToggle = $("#soundToggle");
  const audio = new Audio("assets/audio/birthday-music-box.mp3");
  audio.loop = true;
  audio.preload = "auto";
  audio.volume = 0.72;
  let musicWanted = false;
  let audioErrorShown = false;

  function updateSoundUI(isPlaying) {
    if (!soundToggle) return;
    soundToggle.setAttribute("aria-pressed", String(Boolean(isPlaying)));
    soundToggle.setAttribute("aria-label", isPlaying ? "暂停音乐盒" : "播放音乐盒");
  }

  function startMusic(restart) {
    musicWanted = true;
    audioErrorShown = false;
    if (restart) {
      try {
        if (audio.readyState > 0) audio.currentTime = 0;
      } catch (error) {
        /* 某些浏览器在音频尚未可定位时会抛出异常，忽略即可 */
      }
    }
    let playPromise;
    try {
      playPromise = audio.play();
    } catch (error) {
      playPromise = Promise.reject(error);
    }
    if (playPromise && typeof playPromise.then === "function") {
      playPromise.catch(() => {
        musicWanted = false;
        updateSoundUI(false);
        if (!audioErrorShown) {
          audioErrorShown = true;
          showToast("音乐盒暂时没有声音，再点一下右上角的“音乐盒”试试。", 3600);
        }
      });
    }
  }

  function stopMusic() {
    musicWanted = false;
    audio.pause();
    updateSoundUI(false);
  }

  function initMusic() {
    audio.addEventListener("play", () => updateSoundUI(true));
    audio.addEventListener("pause", () => updateSoundUI(false));
    audio.addEventListener("error", () => {
      updateSoundUI(false);
      if (musicWanted && !audioErrorShown) {
        audioErrorShown = true;
        showToast("音乐盒加载失败了，刷新页面再试试。", 3600);
      }
    });

    if (soundToggle) {
      soundToggle.addEventListener("click", () => {
        if (audio.paused) {
          startMusic(false);
        } else {
          stopMusic();
        }
      });
    }

    document.addEventListener("visibilitychange", () => {
      if (document.hidden) {
        if (!audio.paused) audio.pause();
      } else if (musicWanted) {
        startMusic(false);
      }
    });
  }

  /* ---------- 开场信封和滚动显现 ---------- */

  const intro = $("#intro");
  const site = $("#site");
  const hero = $(".hero");
  const introOpenButton = $("#introOpen");
  const introQuietButton = $("#introQuiet");
  const heroTitle = $("#heroTitle");
  let introVisible = false;
  let introTimer = 0;
  let revealsReady = false;

  function setSiteInert(locked) {
    if (!site) return;
    if (locked) {
      site.setAttribute("inert", "");
    } else {
      site.removeAttribute("inert");
    }
  }

  function setupReveals() {
    if (revealsReady) return;
    revealsReady = true;
    const nodes = $$(".reveal");
    if (!nodes.length) return;

    if (reduceMotion || !("IntersectionObserver" in window)) {
      nodes.forEach((node) => node.classList.add("is-visible"));
      return;
    }

    const observer = new IntersectionObserver(
      (entries, instance) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            instance.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.12, rootMargin: "0px 0px -7% 0px" }
    );
    nodes.forEach((node) => observer.observe(node));
  }

  function dismissIntro(withMusic) {
    if (!introVisible || !intro) return;
    introVisible = false;
    intro.classList.add("is-leaving");
    document.body.classList.remove("is-intro-open");
    setSiteInert(false);
    if (hero) hero.classList.add("is-entered");

    if (withMusic) {
      startMusic(true);
      window.setTimeout(() => spawnFallingPetals(20, 180), 430);
    } else {
      stopMusic();
    }

    const hideDelay = reduceMotion ? 260 : 1180;
    window.clearTimeout(introTimer);
    introTimer = window.setTimeout(() => {
      intro.hidden = true;
      intro.classList.remove("is-leaving");
      if (heroTitle) heroTitle.focus({ preventScroll: true });
    }, hideDelay);

    window.setTimeout(setupReveals, reduceMotion ? 280 : 150);
  }

  function openIntro() {
    if (!intro || introVisible) return;
    window.clearTimeout(introTimer);
    stopMusic();
    introVisible = true;
    intro.hidden = false;
    intro.classList.remove("is-leaving");
    document.body.classList.add("is-intro-open");
    setSiteInert(true);
    window.scrollTo(0, 0);
    window.requestAnimationFrame(() => {
      if (introOpenButton) introOpenButton.focus({ preventScroll: true });
    });
  }

  function handleIntroKeys(event) {
    if (!introVisible) return;
    if (event.key === "Escape") {
      event.preventDefault();
      dismissIntro(false);
      return;
    }
    if (event.key !== "Tab") return;

    const focusable = [introOpenButton, introQuietButton].filter(Boolean);
    if (!focusable.length) return;
    const currentIndex = focusable.indexOf(document.activeElement);

    if (currentIndex === -1) {
      event.preventDefault();
      focusable[0].focus();
    } else if (event.shiftKey && currentIndex === 0) {
      event.preventDefault();
      focusable[focusable.length - 1].focus();
    } else if (!event.shiftKey && currentIndex === focusable.length - 1) {
      event.preventDefault();
      focusable[0].focus();
    }
  }

  function initIntro() {
    if (!intro) {
      if (hero) hero.classList.add("is-entered");
      if (site) site.removeAttribute("inert");
      setupReveals();
      return;
    }

    introVisible = true;
    setSiteInert(true);
    document.body.classList.add("is-intro-open");
    document.addEventListener("keydown", handleIntroKeys);

    if (introOpenButton) {
      introOpenButton.addEventListener("click", () => dismissIntro(true));
    }
    if (introQuietButton) {
      introQuietButton.addEventListener("click", () => dismissIntro(false));
    }

    window.requestAnimationFrame(() => {
      if (introOpenButton) introOpenButton.focus({ preventScroll: true });
    });
  }

  /* ---------- 蛋糕和蜡烛 ---------- */

  const cake = $("#cake");
  const candlesHost = $("#candles");
  const cakeButton = $("#cakeButton");
  const cakeButtonLabel = $("#cakeButtonLabel");
  const cakeResult = $("#cakeResult");
  const cakeHint = $("#cakeHint");
  const candles = [];
  let wasAllOut = false;
  let baseCakeHint = "";

  function setCandleState(candle, lit) {
    candle.classList.toggle("is-lit", lit);
    candle.classList.toggle("is-out", !lit);
    candle.setAttribute("aria-pressed", String(lit));
    candle.setAttribute("aria-label", (lit ? "吹灭" : "点亮") + "第 " + candle.dataset.index + " 支蜡烛");
  }

  function syncCake(allowCelebration) {
    const allOut = candles.length > 0 && candles.every((candle) => !candle.classList.contains("is-lit"));
    const justFinished = allOut && !wasAllOut;

    if (cake) cake.classList.toggle("is-out", allOut);
    if (cakeResult) cakeResult.hidden = !allOut;

    if (cakeButtonLabel) {
      const labelKey = allOut ? "relightLabel" : "blowLabel";
      if (CONFIG.cake && CONFIG.cake[labelKey]) cakeButtonLabel.textContent = interpolate(CONFIG.cake[labelKey]);
    }
    if (cakeHint) {
      if (allOut && CONFIG.cake && CONFIG.cake.doneHint) {
        cakeHint.textContent = interpolate(CONFIG.cake.doneHint);
      } else {
        cakeHint.textContent = baseCakeHint;
      }
    }

    if (justFinished && allowCelebration) {
      spawnPetalBurst(cake);
      spawnFallingPetals(12, 350);
    }
    wasAllOut = allOut;
  }

  function initCake() {
    if (cakeHint) {
      baseCakeHint = cakeHint.textContent;
    }
    if (!candlesHost || !cakeButton) return;

    const amount = 5;
    for (let index = 1; index <= amount; index += 1) {
      const candle = document.createElement("button");
      candle.type = "button";
      candle.className = "candle is-lit";
      candle.dataset.index = String(index);
      candle.setAttribute("aria-pressed", "true");
      candle.innerHTML =
        '<span class="candle__smoke" aria-hidden="true"></span>' +
        '<span class="candle__flame" aria-hidden="true"></span>' +
        '<span class="candle__wick" aria-hidden="true"></span>' +
        '<span class="candle__stick" aria-hidden="true"></span>';
      setCandleState(candle, true);
      candle.addEventListener("click", () => {
        const isLit = candle.classList.contains("is-lit");
        setCandleState(candle, !isLit);
        syncCake(true);
      });
      candlesHost.appendChild(candle);
      candles.push(candle);
    }

    cakeButton.addEventListener("click", () => {
      const allOut = candles.every((candle) => !candle.classList.contains("is-lit"));
      const nextLit = allOut;
      candles.forEach((candle) => setCandleState(candle, nextLit));
      syncCake(!nextLit);
    });

    syncCake(false);
  }

  /* ---------- 分享与重播 ---------- */

  async function copyText(text) {
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(text);
        return true;
      }
    } catch (error) {
      /* 继续尝试更通用的复制方式 */
    }

    try {
      const area = document.createElement("textarea");
      area.value = text;
      area.setAttribute("readonly", "");
      area.style.position = "fixed";
      area.style.top = "0";
      area.style.left = "-9999px";
      area.style.opacity = "0";
      document.body.appendChild(area);
      area.focus();
      area.select();
      area.setSelectionRange(0, area.value.length);
      const copied = document.execCommand("copy");
      document.body.removeChild(area);
      return copied;
    } catch (error) {
      return false;
    }
  }

  function initShare() {
    const shareButton = $("#shareButton");
    const replayButton = $("#replayButton");

    if (shareButton) {
      shareButton.addEventListener("click", async () => {
        const shareUrl = window.location.href.split("#")[0];
        const shareTitle = document.title;
        const shareText = interpolate((CONFIG.closing && CONFIG.closing.shareText) || shareTitle);

        if (navigator.share && navigator.maxTouchPoints > 0) {
          try {
            await navigator.share({ title: shareTitle, text: shareText, url: shareUrl });
            return;
          } catch (error) {
            if (error && error.name === "AbortError") return;
          }
        }

        const copied = await copyText(shareText + "\n" + shareUrl);
        showToast(copied ? "链接已复制，去发给家人吧。" : "复制失败了，请复制浏览器地址栏的网址分享。", 3400);
      });
    }

    if (replayButton) {
      replayButton.addEventListener("click", () => {
        openIntro();
      });
    }
  }

  /* ---------- 顶栏进度与章节高亮 ---------- */

  function initScrollUI() {
    const topbar = $("#topbar");
    const progressBar = $("#progressBar");
    const navLinks = $$("#sideNav a");
    const sections = navLinks
      .map((link) => document.getElementById(link.getAttribute("data-section")))
      .filter(Boolean);
    let ticking = false;

    function update() {
      ticking = false;
      const scrollTop = window.scrollY || window.pageYOffset || 0;
      const maxScroll = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
      const ratio = Math.min(1, Math.max(0, scrollTop / maxScroll));

      if (progressBar) progressBar.style.transform = "scaleX(" + ratio.toFixed(4) + ")";
      if (topbar) topbar.classList.toggle("is-scrolled", scrollTop > 24);

      const probe = scrollTop + window.innerHeight * 0.34;
      let activeId = "";
      sections.forEach((section) => {
        const top = section.getBoundingClientRect().top + scrollTop;
        if (top <= probe) activeId = section.id;
      });
      if (ratio > 0.985 && sections.length) activeId = sections[sections.length - 1].id;
      navLinks.forEach((link) => {
        const isActive = link.getAttribute("data-section") === activeId;
        link.classList.toggle("is-active", isActive);
        if (isActive) link.setAttribute("aria-current", "location");
        else link.removeAttribute("aria-current");
      });
    }

    function requestUpdate() {
      if (ticking) return;
      ticking = true;
      window.requestAnimationFrame(update);
    }

    window.addEventListener("scroll", requestUpdate, { passive: true });
    window.addEventListener("resize", requestUpdate);
    update();
  }

  /* ---------- 启动 ---------- */

  function init() {
    bindContent();
    renderLetter();
    renderMemories();
    renderWishes();
    renderPromises();
    initCake();
    initMusic();
    initIntro();
    initShare();
    initScrollUI();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
