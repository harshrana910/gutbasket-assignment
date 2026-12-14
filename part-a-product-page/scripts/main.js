import { loadOfferConfig, loadProductData, resolveProductKey } from "./dataLoader.js";
import {
  highlightActiveNav,
  renderOfferBanner,
  renderProduct,
  renderStatusNotice,
} from "./renderer.js";

function getOfferReferenceDate() {
  const params = new URLSearchParams(window.location.search);
  const override = params.get("offerDate");
  if (override) {
    const parsed = new Date(override);
    if (!Number.isNaN(parsed.getTime())) {
      return parsed;
    }
  }
  return new Date();
}

function setupPurchaseControls(product) {
  let quantity = 1;
  let cartCount = 0;

  const qtyValue = document.getElementById("qty-value");
  const decreaseBtn = document.getElementById("qty-decrease");
  const increaseBtn = document.getElementById("qty-increase");
  const addToCartBtn = document.getElementById("add-to-cart-btn");
  const cartCountEl = document.getElementById("cart-count");
  const cartFeedback = document.getElementById("cart-feedback");

  const updateQtyDisplay = () => {
    qtyValue.textContent = String(quantity);
    decreaseBtn.disabled = quantity <= 1;
  };

  decreaseBtn.addEventListener("click", () => {
    if (quantity > 1) {
      quantity -= 1;
      updateQtyDisplay();
    }
  });

  increaseBtn.addEventListener("click", () => {
    if (quantity < 20) {
      quantity += 1;
      updateQtyDisplay();
    }
  });

  addToCartBtn.addEventListener("click", () => {
    cartCount += quantity;
    cartCountEl.textContent = String(cartCount);
    cartFeedback.textContent = `Added ${quantity} × ${product.name} to demo cart (frontend preview only — no real order is placed).`;
    cartFeedback.hidden = false;
  });

  updateQtyDisplay();
}

async function init() {
  const { productKey, fellBack, requestedKey } = resolveProductKey();
  highlightActiveNav(productKey);

  if (fellBack) {
    renderStatusNotice(
      `Unknown product "${requestedKey}". Showing Daily Brew Classic Cold Brew instead.`
    );
  } else {
    renderStatusNotice("");
  }

  try {
    const [offerConfig, product] = await Promise.all([
      loadOfferConfig(),
      loadProductData(productKey),
    ]);

    renderOfferBanner(offerConfig, getOfferReferenceDate());
    renderProduct(product);
    setupPurchaseControls(product);
  } catch (err) {
    renderStatusNotice(
      `Unable to load product page data. Make sure you are serving this folder over HTTP (e.g., python -m http.server 8000). Details: ${err.message}`
    );
  }
}

init();
