// Turns the page address into a question for the API, and back.

export type SearchParams = Record<string, string | string[] | undefined>;

// Filters that go to the API exactly as they are.
const SAME_NAME = ["q", "category", "audience", "size", "color", "fabric", "in_stock", "sort", "page"];

/** Keep the filters that have a value, so "?q=&size=M" becomes just { size: "M" }. */
export function readFilters(searchParams: SearchParams): Record<string, string> {
  const filters: Record<string, string> = {};
  for (const name of [...SAME_NAME, "min_price", "max_price"]) {
    const value = searchParams[name];
    const text = (Array.isArray(value) ? value[0] : value)?.trim();
    if (text) filters[name] = text;
  }
  return filters;
}

/** Shoppers type dollars. The API works in cents. */
export function toApiQuery(filters: Record<string, string>): URLSearchParams {
  const query = new URLSearchParams();
  for (const name of SAME_NAME) {
    if (filters[name]) query.set(name, filters[name]);
  }
  for (const name of ["min_price", "max_price"]) {
    const dollars = Number(filters[name]);
    if (filters[name] && dollars >= 0 && dollars <= 100_000) {
      query.set(`${name}_cents`, String(Math.round(dollars * 100)));
    }
  }
  return query;
}

/** The address of the same search on another page of results. */
export function pageLink(filters: Record<string, string>, page: number): string {
  return `/products?${new URLSearchParams({ ...filters, page: String(page) })}`;
}
