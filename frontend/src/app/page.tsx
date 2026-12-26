import { connection } from "next/server";
import { Suspense } from "react";

type Health = { status: string; environment: string };

async function getApiHealth(): Promise<Health | null> {
  const apiUrl = process.env.API_URL ?? "http://localhost:8000";
  try {
    const response = await fetch(`${apiUrl}/health`, {
      cache: "no-store",
      signal: AbortSignal.timeout(5000),
    });
    return response.ok ? await response.json() : null;
  } catch {
    return null;
  }
}

async function ApiStatus() {
  // Wait for a real visit, so the answer is not saved at build time.
  await connection();
  const health = await getApiHealth();

  return health ? `API connected (${health.environment})` : "API not connected";
}

export default function Home() {
  return (
    <main className="mx-auto flex min-h-screen max-w-2xl flex-col justify-center gap-4 p-8">
      <h1 className="text-4xl font-semibold">Clothing Store</h1>
      <p>A demo store that ships from Chicago to anywhere in the US.</p>
      <p role="status">
        <Suspense fallback="Checking the API…">
          <ApiStatus />
        </Suspense>
      </p>
    </main>
  );
}
