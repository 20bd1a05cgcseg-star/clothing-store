import Form from "next/form";
import Link from "next/link";
import { GarmentImage } from "@/components/GarmentImage";
import { AUDIENCE_NAMES } from "@/lib/display";

const PICTURES = {
  men: "/garments/shirts/blue",
  women: "/garments/dresses/red",
  young_adults: "/garments/hoodies/gray",
  kids: "/garments/jackets/yellow",
};

export default function Home() {
  return (
    <>
      <section className="py-6 sm:py-12">
        <h1 className="max-w-xl text-4xl font-semibold tracking-tight text-balance sm:text-5xl">
          Everyday clothes, shipped from Chicago
        </h1>
        <p className="mt-4 text-lg text-quiet">Delivery to all 50 states and Washington, DC.</p>
        <Form action="/products" className="mt-8 flex max-w-xl gap-2">
          <input
            name="q"
            type="search"
            maxLength={100}
            aria-label="Search clothes"
            placeholder="Try “blue hoodie”"
            className="min-w-0 flex-1 rounded-md border border-quiet px-4 py-3"
          />
          <button className="cursor-pointer rounded-md bg-ink px-6 py-3 font-medium text-white hover:bg-lake">
            Search
          </button>
        </Form>
      </section>

      <section aria-label="Shop by age group" className="grid grid-cols-2 gap-4 md:grid-cols-4">
        {Object.entries(PICTURES).map(([audience, picture]) => (
          <Link key={audience} href={`/products?audience=${audience}`} className="group rounded-lg">
            <GarmentImage url={picture} />
            <h2 className="mt-3 font-medium group-hover:underline">
              {AUDIENCE_NAMES[audience as keyof typeof PICTURES]}
            </h2>
          </Link>
        ))}
      </section>
    </>
  );
}
