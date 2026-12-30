import { cache } from "react";

// The shapes of the API's answers. They match backend/app/schemas.py.
export type Audience = "men" | "women" | "young_adults" | "kids";

export type Category = { name: string; slug: string; parent_slug: string | null };

export type ProductCard = {
  id: string;
  name: string;
  brand: string;
  audience: Audience;
  colors: string[];
  image_url: string | null;
  lowest_price_cents: number;
  highest_price_cents: number;
  available: number;
  stock_label: string;
};

export type ProductPage = {
  items: ProductCard[];
  total: number;
  page: number;
  page_count: number;
};

export type Variant = {
  sku: string;
  size: string;
  color: string;
  price_cents: number;
  available: number;
  stock_label: string;
};

export type ProductDetail = {
  id: string;
  name: string;
  description: string;
  brand: string;
  fabric: string;
  audience: Audience;
  category: Category;
  lowest_price_cents: number;
  images: { color: string; url: string }[];
  variants: Variant[];
};

export type FilterOptions = {
  audiences: Audience[];
  categories: Category[];
  sizes: string[];
  colors: string[];
  fabrics: string[];
};

export type Health = { status: string; environment: string; database: string };

// Stock must be live, so answers are never saved for later ("no-store").
async function askApi(path: string): Promise<Response> {
  const apiUrl = process.env.API_URL ?? "http://localhost:8000";
  return fetch(`${apiUrl}${path}`, {
    cache: "no-store",
    signal: AbortSignal.timeout(10_000),
  });
}

async function getJson<T>(path: string): Promise<T> {
  const response = await askApi(path);
  if (!response.ok) {
    throw new Error(`The API answered ${response.status} for ${path.split("?")[0]}`);
  }
  return response.json();
}

export function searchProducts(query: URLSearchParams): Promise<ProductPage> {
  return getJson(`/products?${query}`);
}

export function getFilterOptions(): Promise<FilterOptions> {
  return getJson("/filters");
}

// cache() shares one answer between the page and its title during a single visit.
export const getProduct = cache(async (id: string): Promise<ProductDetail | null> => {
  const response = await askApi(`/products/${encodeURIComponent(id)}`);
  // 404: no such product. 422: the address does not hold a product id at all.
  if (response.status === 404 || response.status === 422) return null;
  if (!response.ok) throw new Error(`The API answered ${response.status} for a product`);
  return response.json();
});

export async function getHealth(): Promise<Health | null> {
  try {
    return await getJson<Health>("/health");
  } catch {
    return null;
  }
}
