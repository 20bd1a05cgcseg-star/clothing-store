import { connection } from "next/server";
import { getHealth } from "@/lib/api";

/** Shows whether the website can reach the API, and the API can reach the database. */
export async function ApiStatus() {
  // Wait for a real visit, so the answer is not saved at build time.
  await connection();
  const health = await getHealth();

  if (!health) return "API not connected";
  return `API connected (${health.environment}), database ${health.database}`;
}
