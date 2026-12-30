import Link from "next/link";

export default function NotFound() {
  return (
    <div className="mx-auto max-w-md py-16 text-center">
      <h1 className="text-2xl font-semibold">We can&apos;t find that page</h1>
      <p className="mt-3 text-quiet">The item may no longer be sold, or the address has a typo.</p>
      <Link href="/products" className="mt-6 inline-block underline">
        See all clothes
      </Link>
    </div>
  );
}
