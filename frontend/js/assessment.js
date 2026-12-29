let allQuestions = [];
let activeQuestions = [];
let currentIndex = 0;
let answers = {}; // { [questionId]: { option_id, tag, text } }

const dimensionBadge = document.getElementById("dimension-badge");
const questionCounter = document.getElementById("question-counter");
const progressTrack = document.querySelector(".progress-track");
const progressFill = document.getElementById("progress-fill");
const questionText = document.getElementById("question-text");
const questionHint = document.getElementById("question-hint");
const mcqContainer = document.getElementById("mcq-container");
const descriptiveContainer = document.getElementById("descriptive-container");
const descriptiveLabel = document.getElementById("descriptive-label");
const descriptiveInput = document.getElementById("descriptive-answer");
const charCount = document.getElementById("char-count");
const errorBox = document.getElementById("assessment-error");
const prevBtn = document.getElementById("prev-btn");
const nextBtn = document.getElementById("next-btn");

function getCsrfToken() {
  const input = document.querySelector('input[name="csrfmiddlewaretoken"]');
  return input ? input.value : "";
}

function getSelectedTags() {
  const tags = new Set();
  Object.values(answers).forEach((ans) => {
    if (ans.tag) tags.add(ans.tag);
  });
  return tags;
}

function rebuildActiveQuestions() {
  const selectedTags = getSelectedTags();
  activeQuestions = allQuestions.filter((q) => {
    if (!q.trigger_option_tag) return true;
    return selectedTags.has(q.trigger_option_tag);
  });
}

function updateCharCount() {
  const len = descriptiveInput.value.trim().length;
  charCount.textContent = `${len} character${len === 1 ? "" : "s"}`;
}

function renderQuestion() {
  rebuildActiveQuestions();
  const q = activeQuestions[currentIndex];
  if (!q) return;

  const saved = answers[q.id] || {};
  errorBox.textContent = "";

  const percent = Math.round(((currentIndex + 1) / activeQuestions.length) * 100);
  dimensionBadge.textContent = `Dimension: ${q.dimension_label}`;
  questionCounter.textContent = `Question ${currentIndex + 1} of ${activeQuestions.length}`;
  progressFill.style.width = `${percent}%`;
  progressTrack.setAttribute("aria-valuenow", String(percent));

  questionText.textContent = q.text;
  questionHint.textContent = q.hint || "";

  if (q.type === "mcq") {
    mcqContainer.style.display = "flex";
    mcqContainer.innerHTML = "";
    q.options.forEach((opt) => {
      const label = document.createElement("label");
      label.className = "option-item";

      const radio = document.createElement("input");
      radio.type = "radio";
      radio.name = "mcq_answer";
      radio.value = String(opt.id);
      radio.dataset.tag = opt.tag;
      if (saved.option_id === opt.id) radio.checked = true;

      const span = document.createElement("span");
      span.textContent = opt.label;

      label.appendChild(radio);
      label.appendChild(span);
      mcqContainer.appendChild(label);
    });
    descriptiveLabel.textContent = "Optional note (you can leave this blank on multiple-choice questions)";
  } else {
    mcqContainer.style.display = "none";
    mcqContainer.innerHTML = "";
    descriptiveLabel.textContent = "Your reflection (required — at least 20 characters)";
  }

  descriptiveInput.value = saved.text || "";
  updateCharCount();

  prevBtn.disabled = currentIndex === 0;
  prevBtn.style.opacity = currentIndex === 0 ? "0.5" : "1";
  nextBtn.textContent =
    currentIndex === activeQuestions.length - 1
      ? "Submit Assessment →"
      : "Next Question →";
}

function saveCurrentAnswer() {
  const q = activeQuestions[currentIndex];
  if (!q) return;
  const selectedRadio = document.querySelector('input[name="mcq_answer"]:checked');
  answers[q.id] = {
    option_id: selectedRadio ? parseInt(selectedRadio.value, 10) : null,
    tag: selectedRadio ? selectedRadio.dataset.tag : null,
    text: descriptiveInput.value.trim(),
  };
}

function validateCurrentAnswer() {
  const q = activeQuestions[currentIndex];
  const current = answers[q.id];

  if (q.type === "mcq" && !current.option_id) {
    errorBox.textContent = "Please select an option before continuing.";
    return false;
  }
  if (q.type === "descriptive" && current.text.length < 20) {
    errorBox.textContent = "Please write at least 20 characters so we can analyze your response.";
    return false;
  }
  return true;
}

async function submitAssessment() {
  nextBtn.disabled = true;
  nextBtn.textContent = "Saving & Scoring...";

  try {
    const res = await fetch("/api/submit-assessment/", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": getCsrfToken(),
      },
      body: JSON.stringify({ answers }),
    });
    const data = await res.json();
    if (!res.ok) {
      errorBox.textContent = data.error || "Something went wrong while saving.";
      nextBtn.disabled = false;
      nextBtn.textContent = "Submit Assessment →";
      return;
    }
    window.location.href = data.redirect_url || "/dashboard/";
  } catch {
    errorBox.textContent = "Network error. Please try again.";
    nextBtn.disabled = false;
    nextBtn.textContent = "Submit Assessment →";
  }
}

descriptiveInput.addEventListener("input", updateCharCount);

prevBtn.addEventListener("click", () => {
  saveCurrentAnswer();
  if (currentIndex > 0) {
    currentIndex--;
    renderQuestion();
  }
});

nextBtn.addEventListener("click", () => {
  saveCurrentAnswer();
  if (!validateCurrentAnswer()) return;

  rebuildActiveQuestions();
  if (currentIndex < activeQuestions.length - 1) {
    currentIndex++;
    renderQuestion();
  } else {
    submitAssessment();
  }
});

// Load questions from Django API on page load
async function initAssessment() {
  try {
    const res = await fetch("/api/questions/");
    const data = await res.json();
    allQuestions = data.questions || [];
    if (allQuestions.length === 0) {
      questionText.textContent = "No assessment questions found. Run seed_ikigai first.";
      return;
    }
    renderQuestion();
  } catch {
    questionText.textContent = "Could not load questions. Please refresh the page.";
  }
}

initAssessment();