document.documentElement.classList.add("has-script");

const find = (name, inside = document) => inside.querySelector(name);
const findAll = (name, inside = document) => [...inside.querySelectorAll(name)];
const KEY = "govbase-design";
const read = () => JSON.parse(sessionStorage.getItem(KEY) ?? "{}");
const save = (more) => sessionStorage.setItem(KEY, JSON.stringify({ ...read(), ...more }));

const MONTHS = { year: 12, quarter: 3, month: 1 };
const nextFor = (plan) => { const day = new Date(); day.setMonth(day.getMonth() + MONTHS[plan]); return day; };
const write = (day) => day.toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" });
const setAll = (name, text) => findAll(name).forEach((part) => { part.textContent = text; });
const say = (input, text) => {
  document.getElementById(input.getAttribute("aria-describedby")).textContent = text;
  input.setAttribute("aria-invalid", String(text !== ""));
  if (text !== "") input.focus();
  return text === "";
};

const showFor = (plan) => {
  setAll("[data-next]", write(nextFor(plan)));
  findAll("[data-for]").forEach((part) => { part.hidden = part.dataset.for !== plan; });
};
for (const form of findAll("form")) form.noValidate = true;

const companies = find("[data-company]");
if (companies) {
  const box = find(".ask-box");
  const last = find(`[data-last="${read().from}"]`);
  if (last) last.hidden = false;
  const goAs = (more, page) => { save({ from: box.dataset.now, ...more }); location.assign(page); };
  for (const button of findAll("[data-company]")) button.addEventListener("click", () => {
    box.dataset.now = button.dataset.company;
    setAll("[data-from]", button.dataset.company);
    box.showModal();
  });
  find("[data-no]").addEventListener("click", () => box.close());
  find("[data-new]").addEventListener("click", () => { sessionStorage.removeItem(KEY); goAs({}, "/welcome/"); });
  find("[data-known]").addEventListener("click", () => goAs({ use: read().use ?? "issues", plan: read().plan ?? "year" }, "/account/"));
}

const openStripe = (order) => {
  const box = find(".ask-box");
  find("[data-no]").onclick = () => box.close();
  find("[data-yes]").onclick = () => { save({ isCancelled: false, ...order }); location.assign("/account/"); };
  box.showModal();
};
const startFree = find("[data-start-free]");
if (startFree) startFree.addEventListener("click", () => openStripe({ plan: "free", news: "You can now use Govbase free." }));

const USES = {
  news: "Write news stories",
  policy: "Study a policy",
  learn: "Learn from other institutions",
  building: "Follow building plans",
  leads: "Find sales leads",
  issue: "Follow an issue",
  clients: "Advise your clients",
};
setAll("[data-use]", USES[read().use] ?? "Start");
const full = find("[data-full]");
if (full) {
  full.addEventListener("change", () => showFor(full.plan.value));
  addEventListener("pageshow", () => showFor(full.plan.value));
  full.addEventListener("submit", (event) => {
    event.preventDefault();
    openStripe({ plan: full.plan.value, way: "card", news: "Your full plan has started." });
  });
}

const account = find(".account");
if (account) {
  const news = find("[data-news]");
  const show = (text = "") => {
    const { plan = "free", way = "card", isCancelled = false } = read();
    const state = plan === "free" ? "free" : isCancelled ? "ended" : "paid";
    findAll("[data-when]").forEach((row) => { row.hidden = row.dataset.when !== state; });
    news.textContent = text;
    if (plan !== "free") showFor(plan);
    setAll("[data-way]", { card: "Card that ends in 4242", apple: "Apple Pay", google: "Google Pay" }[way]);
  };
  const { news: first, name, from = "Google", tool } = read();
  const pick = find("[data-tool]");
  const showSteps = () => findAll("[data-steps]").forEach((part) => { part.hidden = part.dataset.steps !== pick.value; });
  if (find(`[data-steps="${tool}"]`)) pick.value = tool;
  pick.addEventListener("change", showSteps);
  addEventListener("pageshow", showSteps);
  if (name) find("[data-row=name] [data-value]").textContent = name;
  setAll("[data-from]", from);
  show(first);
  save({ news: undefined });

  for (const row of findAll("[data-row]")) {
    const now = find(".row-now", row);
    const form = find("form", row);
    const input = find("input", row);
    const open = (isOpen) => {
      now.hidden = isOpen;
      form.hidden = !isOpen;
      if (isOpen) { input.value = find("[data-value]", row).textContent; input.select(); } else find("[data-edit]", row).focus();
    };
    find("[data-edit]", row).addEventListener("click", () => { news.textContent = ""; open(true); });
    find("[data-stop]", row).addEventListener("click", () => { say(input, ""); open(false); });
    form.addEventListener("submit", (event) => {
      event.preventDefault();
      if (!say(input, input.value.trim() ? "" : "Enter your name.")) return;
      find("[data-value]", row).textContent = input.value.trim();
      save({ name: input.value.trim() });
      news.textContent = "Your name is changed.";
      open(false);
    });
  }

  const manage = (button, text, order) => find(button).addEventListener("click", () => {
    setAll("[data-does]", text);
    openStripe(order);
  });
  manage("[data-cancel]", "cancel your plan", { isCancelled: true, news: "Your plan is cancelled." });
  manage("[data-way-change]", "change how you pay", {});
  manage("[data-keep]", "keep your plan", { news: "Your plan goes on." });
}

const allow = find(".allow");
if (allow) {
  const end = (title, text) => {
    find("[data-end-title]").textContent = title;
    find("[data-end-text]").textContent = text;
    find("[data-ask]").hidden = true;
    find("[data-end]").hidden = false;
    find("[data-end-title]").focus();
  };
  const { tool } = allow.dataset;
  const start = tool[0].toUpperCase() + tool.slice(1);
  find("[data-yes]").addEventListener("click", () => end(`${start} can now use Govbase`, `Go back to ${tool} and ask your first question.`));
  find("[data-no]").addEventListener("click", () => end(`${start} has no access`, "Nothing has changed in your account."));
}
