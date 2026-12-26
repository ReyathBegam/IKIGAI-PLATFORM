// =========================================
// 1. SAMPLE 5-DIMENSION QUESTIONS WITH DYNAMIC BRANCHING
// (In Phase 10, Django will serve these from PostgreSQL)
// =========================================
const baseQuestions = [
  {
    id: "q1_interests",
    dimensionIndex: 1,
    dimension: "Interests",
    type: "mcq",
    text: "When you have free time to learn or build something on your own, what draws you in the most?",
    hint: "Choose the option that feels most natural. Your next question will adapt to this choice.",
    options: [
      { value: "analytical", label: "Solving technical puzzles, writing code, or analyzing data" },
      { value: "creative", label: "Designing visuals, writing stories, or creating digital experiences" },
      { value: "people", label: "Helping others, mentoring, or organizing people around a shared goal" },
      { value: "strategy", label: "Building business ideas, researching markets, or planning projects" },
    ],
  },
  // Dynamic follow-up based on q1_interests
  {
    id: "q2_interests_followup",
    dimensionIndex: 1,
    dimension: "Interests",
    type: "descriptive",
    dynamicFrom: "q1_interests",
    dynamicText: {
      analytical: "You chose analytical problem-solving! Describe a technical problem, code project, or puzzle you really enjoyed figuring out.",
      creative: "You chose creative work! Describe something you designed, wrote, or created that made you feel proud.",
      people: "You chose working with people! Describe a time you helped, taught, or led someone and felt energized.",
      strategy: "You chose strategy & planning! Describe a project, event, or idea you planned from start to finish.",
    },
    text: "Describe a recent project or hobby where you completely lost track of time.",
    hint: "Write at least 20 characters so our AI analyzer can understand your genuine interests.",
  },
  {
    id: "q3_strengths",
    dimensionIndex: 2,
    dimension: "Strengths",
    type: "mcq",
    text: "Which of these strengths do friends, classmates, or teammates most often come to you for?",
    hint: "Pick the area where people already trust your judgment or skills.",
    options: [
      { value: "debugging", label: "Breaking down complex problems into logical steps" },
      { value: "communication", label: "Explaining ideas clearly or presenting to a group" },
      { value: "design", label: "Making things look clean, intuitive, and user-friendly" },
      { value: "execution", label: "Keeping tasks organized and making sure deadlines are met" },
    ],
  },
  {
    id: "q4_values",
    dimensionIndex: 3,
    dimension: "Values",
    type: "mcq",
    text: "What matters most to you in your future career?",
    hint: "Think about what would make your work feel meaningful 5 years from now.",
    options: [
      { value: "impact", label: "Solving real-world problems that positively impact society" },
      { value: "innovation", label: "Working on cutting-edge technology and continuous learning" },
      { value: "autonomy", label: "Having flexibility, independence, and creative freedom" },
      { value: "stability", label: "Strong financial growth, stability, and clear career progression" },
    ],
  },
  {
    id: "q5_opportunities",
    dimensionIndex: 4,
    dimension: "Opportunities",
    type: "mcq",
    text: "Which real-world industry or opportunity area excites you the most right now?",
    hint: "Consider both what the world needs and where you can be rewarded well.",
    options: [
      { value: "software_ai", label: "Software Engineering, AI, and Data-Driven Products" },
      { value: "product_ux", label: "Product Design, UX Research, and Digital Media" },
      { value: "edtech_health", label: "Education, Healthcare, or Sustainability Technology" },
      { value: "fintech_biz", label: "FinTech, Entrepreneurship, and Tech Consulting" },
    ],
  },
  {
    id: "q6_directions",
    dimensionIndex: 5,
    dimension: "Suggested Directions",
    type: "descriptive",
    text: "If you could test-drive any career role for 6 months with zero fear of failure, what would it be and why?",
    hint: "Be honest—this helps connect your dreams with realistic next steps and skills to build.",
  },
];

// =========================================
// 2. STATE & DOM ELEMENTS
// =========================================
const STORAGE_KEY = "ikigai_assessment_draft";
let currentIndex = 0;
let answers = {}; // Example: { q1_interests: { mcq: "analytical", text: "..." } }

const dimensionBadge = document.getElementById("dimension-badge");
const questionCounter = document.getElementById("question-counter");
const progressTrack = document.querySelector(".progress-track");
const progressFill = document.getElementById("progress-fill");
const questionText = document.getElementById("question-text");
const questionHint = document.getElementById("question-hint");
const mcqContainer = document.getElementById("mcq-container");
const descriptiveContainer = document.getElementById("descriptive-container");
const descriptiveInput = document.getElementById("descriptive-answer");
const charCount = document.getElementById("char-count");
const errorBox = document.getElementById("assessment-error");
const prevBtn = document.getElementById("prev-btn");
const saveDraftBtn = document.getElementById("save-draft-btn");
const nextBtn = document.getElementById("next-btn");

// =========================================
// 3. HELPER FUNCTIONS
// =========================================
function loadDraft() {
  const saved = localStorage.getItem(STORAGE_KEY);
  if (saved) {
    try {
      const parsed = JSON.parse(saved);
      answers = parsed.answers || {};
      currentIndex = Math.min(parsed.currentIndex || 0, baseQuestions.length - 1);
    } catch {
      answers = {};
    }
  }
}

function saveDraft(showFeedback = false) {
  saveCurrentAnswer();
  localStorage.setItem(
    STORAGE_KEY,
    JSON.stringify({ currentIndex, answers, savedAt: new Date().toISOString() })
  );
  if (showFeedback) {
    const originalText = saveDraftBtn.textContent;
    saveDraftBtn.textContent = "Saved!";
    setTimeout(() => {
      saveDraftBtn.textContent = originalText;
    }, 1500);
  }
}

function getQuestionText(question) {
  if (question.dynamicFrom && question.dynamicText) {
    const prevChoice = answers[question.dynamicFrom]?.mcq;
    if (prevChoice && question.dynamicText[prevChoice]) {
      return question.dynamicText[prevChoice];
    }
  }
  return question.text;
}

function updateCharCount() {
  const len = descriptiveInput.value.trim().length;
  charCount.textContent = `${len} character${len === 1 ? "" : "s"}`;
}

// =========================================
// 4. RENDER CURRENT QUESTION
// =========================================
function renderQuestion() {
  const q = baseQuestions[currentIndex];
  const savedAnswer = answers[q.id] || {};
  errorBox.textContent = "";

  // Update Progress Header
  const percent = Math.round(((currentIndex + 1) / baseQuestions.length) * 100);
  dimensionBadge.textContent = `Dimension ${q.dimensionIndex} of 5: ${q.dimension}`;
  questionCounter.textContent = `Question ${currentIndex + 1} of ${baseQuestions.length}`;
  progressFill.style.width = `${percent}%`;
  progressTrack.setAttribute("aria-valuenow", String(percent));

  // Update Question Text & Hint
  questionText.textContent = getQuestionText(q);
  questionHint.textContent = q.hint;

  // Render MCQ Options (if MCQ question)
  if (q.type === "mcq") {
    mcqContainer.style.display = "flex";
    mcqContainer.innerHTML = "";
    q.options.forEach((opt) => {
      const label = document.createElement("label");
      label.className = "option-item";

      const radio = document.createElement("input");
      radio.type = "radio";
      radio.name = "mcq_answer";
      radio.value = opt.value;
      if (savedAnswer.mcq === opt.value) {
        radio.checked = true;
      }

      const span = document.createElement("span");
      span.textContent = opt.label;

      label.appendChild(radio);
      label.appendChild(span);
      mcqContainer.appendChild(label);
    });
  } else {
    mcqContainer.style.display = "none";
    mcqContainer.innerHTML = "";
  }

  // Update Descriptive Box
  descriptiveInput.value = savedAnswer.text || "";
  updateCharCount();

  // Update Buttons
  prevBtn.disabled = currentIndex === 0;
  prevBtn.style.opacity = currentIndex === 0 ? "0.5" : "1";
  nextBtn.textContent =
    currentIndex === baseQuestions.length - 1
      ? "Finish & View Dashboard →"
      : "Next Question →";
}

// =========================================
// 5. SAVE & VALIDATE CURRENT ANSWER
// =========================================
function saveCurrentAnswer() {
  const q = baseQuestions[currentIndex];
  const selectedRadio = document.querySelector('input[name="mcq_answer"]:checked');
  answers[q.id] = {
    dimension: q.dimension,
    mcq: selectedRadio ? selectedRadio.value : null,
    text: descriptiveInput.value.trim(),
  };
}

function validateCurrentAnswer() {
  const q = baseQuestions[currentIndex];
  const current = answers[q.id];

  if (q.type === "mcq" && !current.mcq) {
    errorBox.textContent = "Please select an option before continuing.";
    return false;
  }

  if (q.type === "descriptive" && current.text.length < 20) {
    errorBox.textContent = "Please write at least 20 characters so we can give you meaningful career insights.";
    return false;
  }

  return true;
}

// =========================================
// 6. EVENT LISTENERS
// =========================================
descriptiveInput.addEventListener("input", updateCharCount);

prevBtn.addEventListener("click", () => {
  saveCurrentAnswer();
  if (currentIndex > 0) {
    currentIndex--;
    renderQuestion();
  }
});

saveDraftBtn.addEventListener("click", () => {
  saveDraft(true);
});

nextBtn.addEventListener("click", () => {
  saveCurrentAnswer();
  if (!validateCurrentAnswer()) return;

  if (currentIndex < baseQuestions.length - 1) {
    currentIndex++;
    saveDraft(false);
    renderQuestion();
  } else {
    // Completed all questions: save final responses and go to dashboard
    localStorage.setItem("ikigai_last_submission", JSON.stringify(answers));
    localStorage.removeItem(STORAGE_KEY);
    window.location.href = "dashboard.html";
  }
});

// Initialize on page load
loadDraft();
renderQuestion();