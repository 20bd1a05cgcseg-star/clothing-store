import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { Suspense } from "react";
import { GarmentImage } from "@/components/GarmentImage";
import { getProduct } from "@/lib/api";
import { AUDIENCE_NAMES, colorCode, formatPrice } from "@/lib/display";

type Props = PageProps<"/products/[id]">;

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const product = await getProduct((await params).id).catch(() => null);
  return { title: product?.name ?? "Product" };
}

export default function ProductPage({ params, searchParams }: Props) {
  return (
    <Suspense fallback={<p className="py-12 text-quiet">Loading…</p>}>
      <ProductDetails params={params} searchParams={searchParams} />
    </Suspense>
  );
}

async function ProductDetails({ params, searchParams }: Pick<Props, "params" | "searchParams">) {
  const { id } = await params;
  const { color: requestedColor } = await searchParams;
  const product = await getProduct(id);
  if (!product) notFound();

  const colors = [...new Set(product.variants.map((variant) => variant.color))];
  const color = colors.find((name) => name === requestedColor) ?? colors[0];
  const sizes = product.variants.filter((variant) => variant.color === color);
  const hasOnePrice = product.variants.every(
    (variant) => variant.price_cents === product.lowest_price_cents,
  );
  const image = product.images.find((picture) => picture.color === color);

  return (
    <article className="grid gap-8 md:grid-cols-2 lg:gap-14">
      <GarmentImage url={image?.url ?? null} alt={`${product.name} in ${color.toLowerCase()}`} />

      <div>
        <p className="text-sm text-quiet">
          <Link href={`/products?audience=${product.audience}`} className="underline">
            {AUDIENCE_NAMES[product.audience]}
          </Link>
          {" / "}
          <Link
            href={`/products?audience=${product.audience}&category=${product.category.slug}`}
            className="underline"
          >
            {product.category.name}
          </Link>
        </p>
        <h1 className="mt-2 text-3xl font-semibold tracking-tight">{product.name}</h1>
        <p className="mt-1 text-quiet">{product.brand}</p>
        <p className="mt-4 text-xl">
          {hasOnePrice ? "" : "From "}
          {formatPrice(product.lowest_price_cents)}
        </p>
        <p className="mt-4">{product.description}</p>
        <p className="mt-2 text-quiet">Fabric: {product.fabric}</p>

        <h2 className="mt-8 font-medium">Color: {color}</h2>
        <div className="mt-2 flex gap-3">
          {colors.map((name) => (
            <Link
              key={name}
              href={`/products/${product.id}?color=${encodeURIComponent(name)}`}
              aria-label={name}
              aria-current={name === color ? "true" : undefined}
              scroll={false}
              className="size-9 rounded-full border border-ink/30 ring-ink ring-offset-2 aria-[current]:ring-2"
              style={{ backgroundColor: colorCode(name) }}
            />
          ))}
        </div>

        <h2 className="mt-8 font-medium">Sizes and stock</h2>
        <ul className="mt-2 divide-y divide-line border-y border-line">
          {sizes.map((variant) => {
            const soldOut = variant.available === 0;
            return (
              <li
                key={variant.sku}
                className={`grid grid-cols-[4rem_5rem_1fr] gap-4 py-2.5 ${soldOut ? "text-quiet" : ""}`}
              >
                <span className={soldOut ? "line-through" : "font-medium"}>{variant.size}</span>
                <span>{formatPrice(variant.price_cents)}</span>
                <span className="text-right">{variant.stock_label}</span>
              </li>
            );
          })}
        </ul>
        <p className="mt-4 text-sm text-quiet">Online ordering is coming soon.</p>
      </div>
    </article>
  );
}
