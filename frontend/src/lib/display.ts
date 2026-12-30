import type { Audience } from "./api";

export const AUDIENCE_NAMES: Record<Audience, string> = {
  men: "Men",
  women: "Women",
  young_adults: "Young adults",
  kids: "Kids",
};

// The screen color for each color name in the catalog.
export const COLOR_CODES: Record<string, string> = {
  beige: "#d9c4a0",
  black: "#2b2d33",
  blue: "#4f86c6",
  gray: "#a3a8b0",
  green: "#5b8a68",
  navy: "#2a3b63",
  pink: "#eda9b8",
  red: "#c4453f",
  white: "#ffffff",
  yellow: "#f0c64a",
};

export function colorCode(name: string): string {
  return COLOR_CODES[name.toLowerCase()] ?? "#cccccc";
}

// Prices are stored as whole cents and turned into dollars only here, for display.
export function formatPrice(cents: number): string {
  return (cents / 100).toLocaleString("en-US", { style: "currency", currency: "USD" });
}
