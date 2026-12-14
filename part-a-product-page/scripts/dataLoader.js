const PRODUCT_FILES = {
  classic: "./data/classic.json",
  hazelnut: "./data/hazelnut.json",
};

const DEFAULT_PRODUCT = "classic";

/**
 * Resolve the ?product= query parameter with a safe fallback to classic.
 */
export function resolveProductKey(search = window.location.search) {
  const params = new URLSearchParams(search);
  const raw = params.get("product");

  if (!raw) {
    return { productKey: DEFAULT_PRODUCT, fellBack: false, requestedKey: null };
  }

  const normalized = raw.trim().toLowerCase();
  if (Object.prototype.hasOwnProperty.call(PRODUCT_FILES, normalized)) {
    return { productKey: normalized, fellBack: false, requestedKey: normalized };
  }

  return {
    productKey: DEFAULT_PRODUCT,
    fellBack: true,
    requestedKey: raw,
  };
}

/**
 * Fetch product JSON for a validated product key.
 */
export async function loadProductData(productKey) {
  const path = PRODUCT_FILES[productKey] || PRODUCT_FILES[DEFAULT_PRODUCT];
  const response = await fetch(path);
  if (!response.ok) {
    throw new Error(`Failed to load product data (${response.status})`);
  }
  return response.json();
}

/**
 * Fetch promotional offer configuration.
 */
export async function loadOfferConfig() {
  try {
    const response = await fetch("./config/offer.json");
    if (!response.ok) {
      return null;
    }
    return await response.json();
  } catch {
    return null;
  }
}
