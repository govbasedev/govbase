document.documentElement.classList.add("has-script");

const header = document.querySelector(".header");
const setHeader = () => header.classList.toggle("is-low", scrollY > 8);
addEventListener("scroll", setHeader, { passive: true });
setHeader();

const lateButton = document.querySelector("[data-late]");
const heroButtons = document.querySelector("[data-hero]");
if (lateButton && heroButtons) {
  new IntersectionObserver(([entry]) => {
    lateButton.classList.toggle("is-shown", !entry.isIntersecting && entry.boundingClientRect.top < 100);
  }, { rootMargin: "-68px 0px 0px" }).observe(heroButtons);
}

for (const section of document.querySelectorAll(".inside")) {
  const topics = [...section.querySelectorAll(".topics li")];
  const panels = [...section.querySelectorAll(".panel")];
  topics[0]?.classList.add("is-now");
  const panelWatcher = new IntersectionObserver((entries) => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      topics.forEach((topic, place) => topic.classList.toggle("is-now", place === panels.indexOf(entry.target)));
    }
  }, { rootMargin: "-50% 0px -50%" });
  panels.forEach((panel) => panelWatcher.observe(panel));
}

const movingWindow = document.querySelector(".window");
movingWindow?.querySelector(".pause").addEventListener("click", (event) => {
  const isStill = movingWindow.classList.toggle("is-still");
  event.currentTarget.setAttribute("aria-label", isStill ? "Start the moving cards" : "Stop the moving cards");
});

for (const card of document.querySelectorAll(".asks li")) {
  const done = card.querySelector(".done");
  card.querySelector(".copy").addEventListener("click", async () => {
    await navigator.clipboard.writeText(card.querySelector(".ask-text").textContent);
    done.textContent = "Copied";
    setTimeout(() => { done.textContent = ""; }, 2000);
  });
  const more = card.querySelector(".expand");
  more.addEventListener("click", () => {
    const text = card.querySelector(".ask-more");
    text.hidden = !text.hidden;
    more.setAttribute("aria-expanded", String(!text.hidden));
  });
}

const addressButton = document.querySelector("[data-copy]");
addressButton?.addEventListener("click", async () => {
  await navigator.clipboard.writeText(document.querySelector(".address code").textContent);
  addressButton.textContent = "Copied";
  setTimeout(() => { addressButton.textContent = "Copy"; }, 2000);
});

const quote = document.querySelector(".quote");
if (quote) {
  const slides = [...quote.querySelectorAll("figure")];
  const dots = [...quote.querySelectorAll(".dot")];
  const [beforeButton, nextButton] = quote.querySelectorAll(".quote-move");
  let shownPlace = 0;

  const show = (place) => {
    shownPlace = (place + slides.length) % slides.length;
    slides.forEach((slide, at) => slide.classList.toggle("is-shown", at === shownPlace));
    dots.forEach((dot, at) => {
      if (at === shownPlace) dot.setAttribute("aria-current", "true");
      else dot.removeAttribute("aria-current");
    });
    quote.querySelector("[role=status]").textContent = `Example ${shownPlace + 1} of ${slides.length}`;
  };

  beforeButton.addEventListener("click", () => show(shownPlace - 1));
  nextButton.addEventListener("click", () => show(shownPlace + 1));
  dots.forEach((dot, at) => dot.addEventListener("click", () => show(at)));
  for (const control of [beforeButton, nextButton, quote.querySelector(".quote-dots")]) control.hidden = false;
}

const hiddenLow = { opacity: 0, transform: "translateY(.625rem)" };
const shownInPlace = { opacity: 1, transform: "none" };

if (!matchMedia("(prefers-reduced-motion: reduce)").matches) {
  for (const scene of document.querySelectorAll(".scene")) {
    const alert = scene.querySelector(".scene-alert");
    const rowGapInMs = alert ? 300 : 650;
    const moves = [];
    const addMove = (element, startInMs, moveInMs, from, to, pseudoElement) => {
      moves.push(element.animate([from, to], { delay: startInMs, duration: moveInMs, easing: "cubic-bezier(.2, .7, .2, 1)", fill: "both", pseudoElement }));
    };

    addMove(scene.querySelector(".scene-ask"), 200, 500, hiddenLow, shownInPlace);
    addMove(scene.querySelector(".scene-card"), 800, 800, { transform: "translateY(105%)" }, { transform: "none" });
    scene.querySelectorAll(".scene-card li").forEach((row, place) => {
      const startInMs = 1500 + place * rowGapInMs;
      const mark = row.querySelector("mark");
      const toggle = row.querySelector("i");
      addMove(row, startInMs, 500, hiddenLow, shownInPlace);
      if (mark) addMove(mark, startInMs + 450, 800, { backgroundSize: "0% 100%" }, { backgroundSize: "100% 100%" });
      if (toggle) {
        addMove(toggle, startInMs + 350, 300, { backgroundColor: "#c4c4c4" }, { backgroundColor: "#141414" });
        addMove(toggle, startInMs + 350, 300, { transform: "translateX(-1rem)" }, { transform: "none" }, "::before");
      }
      if (row.matches(".path li:not(:last-child)")) addMove(row, startInMs + 350, 450, { transform: "scaleY(0)" }, { transform: "none" }, "::after");
    });
    if (alert) addMove(alert, 3500, 600, { opacity: 0, transform: "translateY(1.5rem) scale(.95)" }, shownInPlace);

    for (const move of moves) move.pause();
    new IntersectionObserver(([entry]) => {
      if (!entry.isIntersecting) return;
      for (const move of moves) if (move.playState === "paused") move.play();
    }, { rootMargin: "0px 0px -25%" }).observe(scene);
    new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting) return;
      for (const move of moves) {
        move.pause();
        move.currentTime = 0;
      }
    }).observe(scene);
    scene.addEventListener("focusin", () => {
      for (const move of moves) move.finish();
    });
  }
}

const example = document.querySelector(".video");
if (example && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
  const lengthInMs = 18000;
  const fadeInMs = 500;
  const isOneColumn = matchMedia("(max-width: 64rem)").matches;
  const paperAtInMs = isOneColumn ? 8200 : 4100;
  const answerAtInMs = isOneColumn ? 4300 : 7000;
  const find = (selector) => [...example.querySelectorAll(selector)];
  const moves = [];
  const addMove = (element, startInMs, moveInMs, from, to) => {
    moves.push(element.animate([
      { ...from, offset: 0 },
      { ...from, offset: startInMs / lengthInMs, easing: "cubic-bezier(.2, .7, .2, 1)" },
      { ...to, offset: (startInMs + moveInMs) / lengthInMs },
      { ...to, offset: 1 },
    ], { duration: lengthInMs, iterations: Infinity }));
  };
  const splitWords = (paragraph) => {
    const words = paragraph.textContent.split(" ").map((word) => {
      const span = document.createElement("span");
      span.textContent = word;
      return span;
    });
    paragraph.replaceChildren(...words.flatMap((word) => [word, " "]));
    return words;
  };

  addMove(find(".ask")[0], 400, 500, hiddenLow, shownInPlace);
  find(".steps li").forEach((step, place) => {
    addMove(step, 1400 + place * 1000, 400, hiddenLow, shownInPlace);
    addMove(step.querySelector("b"), 1850 + place * 1000, 300, { opacity: 0 }, { opacity: 1 });
  });
  addMove(find(".sheet")[0], paperAtInMs, 900, { transform: "translateY(105%)" }, { transform: "none" });
  addMove(find("mark")[0], paperAtInMs + 1100, 1500, { backgroundSize: "0% 100%" }, { backgroundSize: "100% 100%" });
  splitWords(find(".answer > p")[0]).forEach((word, place) => {
    addMove(word, answerAtInMs + place * 70, 250, { opacity: 0 }, { opacity: 1 });
  });
  find(".costs tr").forEach((row, place) => addMove(row, answerAtInMs + 2100 + place * 300, 400, { opacity: 0 }, { opacity: 1 }));
  addMove(find(".answer > p")[1], answerAtInMs + 3300, 500, hiddenLow, shownInPlace);
  addMove(find(".dark-grid")[0], lengthInMs - fadeInMs, fadeInMs - 1, { opacity: 1 }, { opacity: 0 });

  const playButton = example.querySelector(".play");
  let isStopped = false;
  let isInView = false;
  const setMoves = () => {
    for (const move of moves) {
      if (isInView && !isStopped) move.play();
      else move.pause();
    }
    playButton.classList.toggle("is-stopped", isStopped);
    playButton.setAttribute("aria-label", isStopped ? "Play the example" : "Stop the example");
  };
  playButton.hidden = false;
  playButton.addEventListener("click", () => {
    isStopped = !isStopped;
    setMoves();
  });
  example.querySelector(".cite").addEventListener("focus", () => {
    isStopped = true;
    for (const move of moves) move.currentTime = lengthInMs - fadeInMs - 1;
    setMoves();
  });
  setMoves();
  new IntersectionObserver(([entry]) => {
    isInView = entry.isIntersecting;
    setMoves();
  }, { rootMargin: "-25% 0px" }).observe(example.querySelector(".dark"));
}
