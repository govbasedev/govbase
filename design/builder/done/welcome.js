const welcome = document.querySelector(".welcome");
const form = welcome.querySelector(".welcome-form");
const questions = [...form.querySelectorAll(".asked")];
const note = form.querySelector(".welcome-note");
const lastStep = questions.length;
let stepNow = 1;
form.noValidate = true;

const readMissing = (question) => {
  const picked = question.querySelector("input:checked");
  if (!picked) return "Pick one answer to go on.";
  const own = question.querySelector(".own input");
  return picked.value === "other" && own.value.trim() === "" ? "Write a few words to go on." : "";
};

const readStep = () => {
  const firstOpen = questions.findIndex((question) => readMissing(question) !== "") + 1;
  return Math.min(history.state?.step ?? 1, firstOpen || lastStep);
};

const showStep = (step, isMove) => {
  stepNow = step;
  welcome.dataset.now = String(step);
  note.textContent = "";
  form.querySelector(".steps b").textContent = String(step);
  if (!isMove) return;
  scrollTo({ top: 0, behavior: "instant" });
  questions[step - 1].querySelector("legend").focus({ preventScroll: true });
};

const saveUse = () => {
  const saved = JSON.parse(sessionStorage.getItem("govbase-design") ?? "{}");
  sessionStorage.setItem("govbase-design", JSON.stringify({ ...saved, tool: form.tool.value, use: form.use.value }));
};
const goTo = (step) => {
  if (step > lastStep) {
    saveUse();
    return location.assign("/plan/");
  }
  history.pushState({ step }, "");
  showStep(step, true);
};

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const question = questions[stepNow - 1];
  const missing = readMissing(question);
  note.textContent = missing;
  if (missing === "") return goTo(stepNow + 1);
  (question.querySelector("[value=other]:checked") ? question.querySelector(".own input") : question.querySelector(".choice input")).focus();
  form.querySelector(".welcome-end").scrollIntoView({ block: "nearest" });
});

form.querySelector("[data-back]").addEventListener("click", () => goTo(stepNow - 1));
form.addEventListener("input", () => { note.textContent = ""; });
form.addEventListener("change", (event) => {
  if (event.target.value === "other" && event.target.type === "radio") event.target.closest(".asked").querySelector(".own input").focus();
});
addEventListener("popstate", () => showStep(readStep(), true));
showStep(readStep(), false);
