import { renderReviewsSection } from "./reviews.js";

/**
 * Determine whether the promotional offer is active for the given reference date.
 */
export function isOfferActive(offerConfig, referenceDate = new Date()) {
  if (!offerConfig || offerConfig.enabled !== true) {
    return false;
  }

  const start = new Date(offerConfig.startDate);
  const end = new Date(offerConfig.endDate);
  if (Number.isNaN(start.getTime()) || Number.isNaN(end.getTime())) {
    return false;
  }

  const nowMs = referenceDate.getTime();
  return nowMs >= start.getTime() && nowMs <= end.getTime();
}

/**
 * Render or hide the promotional banner based on config and date window.
 */
export function renderOfferBanner(offerConfig, referenceDate = new Date()) {
  const banner = document.getElementById("offer-banner");
  const textEl = document.getElementById("offer-banner-text");
  if (!banner || !textEl) return;

  if (isOfferActive(offerConfig, referenceDate) && offerConfig.bannerText) {
    textEl.textContent = offerConfig.bannerText;
    banner.hidden = false;
  } else {
    textEl.textContent = "";
    banner.hidden = true;
  }
}

/**
 * Render status or fallback notice.
 */
export function renderStatusNotice(message) {
  const notice = document.getElementById("status-notice");
  if (!notice) return;

  if (!message) {
    notice.textContent = "";
    notice.hidden = true;
    return;
  }

  notice.textContent = message;
  notice.hidden = false;
}

/**
 * Highlight active product navigation link.
 */
export function highlightActiveNav(productKey) {
  const links = document.querySelectorAll(".product-nav__link");
  links.forEach((link) => {
    const isMatch = link.dataset.product === productKey;
    link.classList.toggle("is-active", isMatch);
    if (isMatch) {
      link.setAttribute("aria-current", "page");
    } else {
      link.removeAttribute("aria-current");
    }
  });
}

/**
 * Render pricing block (supports verified numeric pricing or unconfirmed demo pricing).
 */
function renderPricing(product) {
  const priceEl = document.getElementById("product-price");
  const mrpEl = document.getElementById("product-mrp");
  const savingsEl = document.getElementById("product-savings");
  const noteEl = document.getElementById("product-price-note");

  const currency = product.currency || "₹";
  const hasNumericPrice = typeof product.price === "number";
  const hasNumericMrp = typeof product.mrp === "number" && product.mrp > 0;

  if (hasNumericPrice) {
    priceEl.textContent = `${currency}${product.price}`;
    if (hasNumericMrp && product.mrp > product.price) {
      const savings = product.mrp - product.price;
      const percent = Math.round((savings / product.mrp) * 100);
      mrpEl.textContent = `MRP ${currency}${product.mrp}`;
      mrpEl.hidden = false;
      savingsEl.textContent = `Save ${currency}${savings} (${percent}%)`;
      savingsEl.hidden = false;
    } else {
      mrpEl.hidden = true;
      savingsEl.hidden = true;
    }
  } else {
    priceEl.textContent = "Price: Demo / Unconfirmed";
    mrpEl.hidden = true;
    savingsEl.hidden = true;
  }

  noteEl.textContent = product.priceNote || "";
}

/**
 * Render FAQ accordion items.
 */
function renderFaqs(faqs) {
  const container = document.getElementById("faq-list");
  container.innerHTML = "";

  if (!Array.isArray(faqs) || faqs.length === 0) {
    const empty = document.createElement("p");
    empty.textContent = "No FAQs available for this product.";
    container.appendChild(empty);
    return;
  }

  faqs.forEach((item, index) => {
    const wrapper = document.createElement("div");
    wrapper.className = "faq-item";

    const button = document.createElement("button");
    button.type = "button";
    button.className = "faq-question";
    button.setAttribute("aria-expanded", "false");
    button.setAttribute("aria-controls", `faq-answer-${index}`);

    const qText = document.createElement("span");
    qText.textContent = item.question;

    const icon = document.createElement("span");
    icon.className = "faq-icon";
    icon.setAttribute("aria-hidden", "true");
    icon.textContent = "+";

    button.append(qText, icon);

    const answer = document.createElement("div");
    answer.id = `faq-answer-${index}`;
    answer.className = "faq-answer";
    answer.hidden = true;
    answer.textContent = item.answer;

    button.addEventListener("click", () => {
      const expanded = button.getAttribute("aria-expanded") === "true";
      button.setAttribute("aria-expanded", String(!expanded));
      answer.hidden = expanded;
      icon.textContent = expanded ? "+" : "−";
    });

    wrapper.append(button, answer);
    container.appendChild(wrapper);
  });
}

/**
 * Render the entire product page from a product JSON object.
 */
export function renderProduct(product) {
  document.title = `${product.brand} — ${product.name}`;

  const img = document.getElementById("product-image");
  img.src = product.image;
  img.alt = product.imageAlt || product.name;

  document.getElementById("product-brand").textContent = product.brand;
  document.getElementById("product-badge").textContent = product.badge || "";
  document.getElementById("product-title").textContent = product.name;
  document.getElementById("product-pack").textContent = product.packSize || "";
  document.getElementById("product-summary").textContent = product.summary || "";

  renderPricing(product);

  const benefitsList = document.getElementById("product-benefits");
  benefitsList.innerHTML = "";
  (product.benefits || []).forEach((benefit) => {
    const li = document.createElement("li");
    li.textContent = benefit;
    benefitsList.appendChild(li);
  });

  document.getElementById("product-ingredients").textContent = product.ingredients || "";
  document.getElementById("product-serving").textContent = product.servingSuggestions || "";
  document.getElementById("product-storage").textContent = product.storage || "";
  document.getElementById("product-caffeine").textContent = product.caffeine || "";

  renderFaqs(product.faqs);
  renderReviewsSection(product);
}
