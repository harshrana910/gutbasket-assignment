const STORAGE_PREFIX = "gutbasket_demo_reviews_";

function getStorageKey(productId) {
  return `${STORAGE_PREFIX}${productId || "classic"}`;
}

export function loadDemoReviews(productId) {
  try {
    const raw = window.localStorage.getItem(getStorageKey(productId));
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

export function saveDemoReviews(productId, reviews) {
  try {
    window.localStorage.setItem(getStorageKey(productId), JSON.stringify(reviews));
    return true;
  } catch {
    return false;
  }
}

export function validateReviewInput({ name, rating, text }) {
  const trimmedName = (name || "").trim();
  const trimmedText = (text || "").trim();
  const numericRating = Number(rating);

  if (trimmedName.length < 2) {
    return { valid: false, error: "Please enter a reviewer name (at least 2 characters)." };
  }
  if (!Number.isInteger(numericRating) || numericRating < 1 || numericRating > 5) {
    return { valid: false, error: "Please select a rating between 1 and 5 stars." };
  }
  if (trimmedText.length < 10) {
    return { valid: false, error: "Please enter a review of at least 10 characters." };
  }

  return {
    valid: true,
    error: "",
    cleaned: {
      name: trimmedName,
      rating: numericRating,
      text: trimmedText,
    },
  };
}

function formatStars(rating) {
  return "★".repeat(rating) + "☆".repeat(5 - rating);
}

function renderReviewList(listContainer, demoReviews) {
  listContainer.innerHTML = "";

  // Honest verified-reviews empty state (always shown since no backend exists)
  const emptyCard = document.createElement("div");
  emptyCard.className = "reviews-empty";

  const emptyTitle = document.createElement("p");
  emptyTitle.className = "reviews-empty__title";
  emptyTitle.textContent = "No verified customer reviews yet.";

  const emptySub = document.createElement("p");
  emptySub.className = "reviews-empty__sub";
  emptySub.textContent = "Customer reviews will appear here once available.";

  emptyCard.append(emptyTitle, emptySub);
  listContainer.appendChild(emptyCard);

  if (demoReviews.length === 0) {
    return;
  }

  const demoSection = document.createElement("div");
  demoSection.className = "demo-reviews-list";

  const demoHeading = document.createElement("h3");
  demoHeading.className = "demo-reviews-list__heading";
  demoHeading.textContent = "Local Demo Reviews (Browser Only — Not Verified)";
  demoSection.appendChild(demoHeading);

  demoReviews.forEach((item) => {
    const card = document.createElement("article");
    card.className = "demo-review-card";

    const header = document.createElement("div");
    header.className = "demo-review-card__header";

    const author = document.createElement("strong");
    author.className = "demo-review-card__author";
    author.textContent = item.name;

    const badge = document.createElement("span");
    badge.className = "badge badge--demo-review";
    badge.textContent = "Local Demo Review";

    header.append(author, badge);

    const ratingEl = document.createElement("div");
    ratingEl.className = "demo-review-card__rating";
    ratingEl.setAttribute("aria-label", `${item.rating} out of 5 stars`);
    ratingEl.textContent = `${formatStars(item.rating)} (${item.rating}/5)`;

    const body = document.createElement("p");
    body.className = "demo-review-card__body";
    body.textContent = item.text;

    const footnote = document.createElement("p");
    footnote.className = "demo-review-card__footnote";
    footnote.textContent =
      "Saved in localStorage only — not a verified or published customer review.";

    card.append(header, ratingEl, body, footnote);
    demoSection.appendChild(card);
  });

  listContainer.appendChild(demoSection);
}

export function renderReviewsSection(product) {
  const container = document.getElementById("reviews-container");
  if (!container) return;

  const productId = product.id || "classic";
  let demoReviews = loadDemoReviews(productId);

  container.innerHTML = "";
  container.className = "reviews-layout";

  const listPanel = document.createElement("div");
  listPanel.className = "reviews-list-panel";
  renderReviewList(listPanel, demoReviews);

  const formPanel = document.createElement("div");
  formPanel.className = "reviews-form-panel";

  const formTitle = document.createElement("h3");
  formTitle.className = "reviews-form__title";
  formTitle.textContent = "Demo Review Form";

  const disclaimer = document.createElement("p");
  disclaimer.className = "reviews-form__disclaimer";
  disclaimer.textContent =
    "Demo only: Submitted reviews are stored in your browser's localStorage and labelled Local Demo Review. They are not verified or published customer reviews.";

  const form = document.createElement("form");
  form.className = "demo-review-form";
  form.noValidate = true;

  // Name field
  const nameGroup = document.createElement("div");
  nameGroup.className = "form-field";
  const nameLabel = document.createElement("label");
  nameLabel.htmlFor = "demo-review-name";
  nameLabel.textContent = "Reviewer name";
  const nameInput = document.createElement("input");
  nameInput.type = "text";
  nameInput.id = "demo-review-name";
  nameInput.name = "name";
  nameInput.required = true;
  nameInput.maxLength = 60;
  nameInput.placeholder = "Your name";
  nameGroup.append(nameLabel, nameInput);

  // Rating field
  const ratingGroup = document.createElement("div");
  ratingGroup.className = "form-field";
  const ratingLabel = document.createElement("label");
  ratingLabel.htmlFor = "demo-review-rating";
  ratingLabel.textContent = "Rating (1–5 stars)";
  const ratingSelect = document.createElement("select");
  ratingSelect.id = "demo-review-rating";
  ratingSelect.name = "rating";
  ratingSelect.required = true;

  const options = [
    { value: "", label: "Select a rating" },
    { value: "5", label: "5 ★ — Excellent" },
    { value: "4", label: "4 ★ — Good" },
    { value: "3", label: "3 ★ — Average" },
    { value: "2", label: "2 ★ — Fair" },
    { value: "1", label: "1 ★ — Poor" },
  ];
  options.forEach((opt) => {
    const optionEl = document.createElement("option");
    optionEl.value = opt.value;
    optionEl.textContent = opt.label;
    ratingSelect.appendChild(optionEl);
  });
  ratingGroup.append(ratingLabel, ratingSelect);

  // Review text field
  const textGroup = document.createElement("div");
  textGroup.className = "form-field";
  const textLabel = document.createElement("label");
  textLabel.htmlFor = "demo-review-text";
  textLabel.textContent = "Review text";
  const textArea = document.createElement("textarea");
  textArea.id = "demo-review-text";
  textArea.name = "text";
  textArea.rows = 3;
  textArea.required = true;
  textArea.maxLength = 500;
  textArea.placeholder = "Write a demo review (at least 10 characters)...";
  textGroup.append(textLabel, textArea);

  const feedback = document.createElement("p");
  feedback.id = "demo-review-feedback";
  feedback.className = "demo-review-feedback";
  feedback.setAttribute("role", "status");
  feedback.setAttribute("aria-live", "polite");
  feedback.hidden = true;

  const submitBtn = document.createElement("button");
  submitBtn.type = "submit";
  submitBtn.className = "btn-primary";
  submitBtn.textContent = "Submit Demo Review";

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const validation = validateReviewInput({
      name: nameInput.value,
      rating: ratingSelect.value,
      text: textArea.value,
    });

    if (!validation.valid) {
      feedback.textContent = validation.error;
      feedback.className = "demo-review-feedback is-error";
      feedback.hidden = false;
      return;
    }

    const newEntry = {
      ...validation.cleaned,
      createdAt: new Date().toISOString(),
    };
    demoReviews = [newEntry, ...demoReviews];
    saveDemoReviews(productId, demoReviews);
    renderReviewList(listPanel, demoReviews);

    form.reset();
    feedback.textContent =
      "Saved as a Local Demo Review in your browser (not a verified or published review).";
    feedback.className = "demo-review-feedback is-success";
    feedback.hidden = false;
  });

  form.append(nameGroup, ratingGroup, textGroup, feedback, submitBtn);
  formPanel.append(formTitle, disclaimer, form);
  container.append(listPanel, formPanel);
}
