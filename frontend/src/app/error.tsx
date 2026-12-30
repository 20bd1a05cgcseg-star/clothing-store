"use client"; // Error pages run in the browser

export default function ErrorPage({ retry }: { retry: () => void }) {
  return (
    <div className="mx-auto max-w-md py-16 text-center">
      <h1 className="text-2xl font-semibold">We can&apos;t load the clothes right now</h1>
      <p className="mt-3 text-quiet">
        The store may be waking up after a quiet spell, which takes about a minute. Wait a moment,
        then try again.
      </p>
      <button
        onClick={() => retry()}
        className="mt-6 cursor-pointer rounded-md bg-ink px-6 py-2.5 font-medium text-white hover:bg-lake"
      >
        Try again
      </button>
    </div>
  );
}
