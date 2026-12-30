import type { Metadata } from "next";
import Link from "next/link";
import { Suspense } from "react";
import { FilterForm } from "@/components/FilterForm";
import { ProductCard } from "@/components/ProductCard";
import { getFilterOptions, searchProducts } from "@/lib/api";
import { pageLink, readFilters, type SearchParams, toApiQuery } from "@/lib/filters";

export const metadata: Metadata = { title: "Shop clothes" };

export default function ProductsPage({ searchParams }: PageProps<"/products">) {
  return (
    <>
      <h1 className="text-3xl font-semibold tracking-tight">Shop clothes</h1>
      <Suspense fallback={<p className="py-12 text-quiet">Loading clothes…</p>}>
        <SearchResults searchParams={searchParams} />
      </Suspense>
    </>
  );
}

async function SearchResults({ searchParams }: { searchParams: Promise<SearchParams> }) {
  const filters = readFilters(await searchParams);
  // Ask both questions at the same time, so the shopper waits only once.
  const [options, results] = await Promise.all([
    getFilterOptions(),
    searchProducts(toApiQuery(filters)),
  ]);

  return (
    <div className="mt-6 grid gap-8 lg:grid-cols-[15rem_1fr]">
      <aside aria-label="Filters">
        <FilterForm options={options} filters={filters} />
      </aside>

      <section aria-label="Results">
        <p role="status" className="text-quiet">
          {results.total === 1 ? "1 style found" : `${results.total} styles found`}
        </p>

        {results.items.length === 0 && (
          <p className="py-12">
            Nothing matches these choices. Remove one, or{" "}
            <Link href="/products" className="underline">
              see all clothes
            </Link>
            .
          </p>
        )}

        <ul className="mt-4 grid grid-cols-2 gap-x-4 gap-y-8 md:grid-cols-3">
          {results.items.map((product) => (
            <li key={product.id}>
              <ProductCard product={product} chosenColor={filters.color} chosenSize={filters.size} />
            </li>
          ))}
        </ul>

        {results.page_count > 1 && (
          <nav aria-label="Pages" className="mt-10 flex items-center justify-center gap-6">
            {results.page > 1 && (
              <Link href={pageLink(filters, results.page - 1)} className="underline">
                Previous
              </Link>
            )}
            <span>
              Page {results.page} of {results.page_count}
            </span>
            {results.page < results.page_count && (
              <Link href={pageLink(filters, results.page + 1)} className="underline">
                Next
              </Link>
            )}
          </nav>
        )}
      </section>
    </div>
  );
}
