import Link from "next/link";
import type { ProductCard as Product } from "@/lib/api";
import { AUDIENCE_NAMES, colorCode, formatPrice } from "@/lib/display";
import { GarmentImage } from "./GarmentImage";

type Props = { product: Product; chosenColor?: string; chosenSize?: string };

export function ProductCard({ product, chosenColor, chosenSize }: Props) {
  const link = chosenColor
    ? `/products/${product.id}?color=${encodeURIComponent(chosenColor)}`
    : `/products/${product.id}`;
  const hasOnePrice = product.lowest_price_cents === product.highest_price_cents;

  return (
    <Link href={link} className="group block rounded-lg">
      <GarmentImage url={product.image_url} />
      <h3 className="mt-3 font-medium group-hover:underline">{product.name}</h3>
      <p className="text-sm text-quiet">
        {AUDIENCE_NAMES[product.audience]} · {product.brand}
      </p>
      <p className="mt-1">
        {!hasOnePrice && "From "}
        {formatPrice(product.lowest_price_cents)}
      </p>
      <p className={`text-sm ${product.available === 0 ? "text-star" : "text-quiet"}`}>
        {product.stock_label}
        {product.available > 0 && !chosenSize && " across sizes"}
      </p>
      <div className="mt-2 flex gap-1.5">
        <span className="sr-only">Colors: {product.colors.join(", ")}</span>
        {product.colors.map((color) => (
          <span
            key={color}
            title={color}
            className="size-4 rounded-full border border-ink/30"
            style={{ backgroundColor: colorCode(color) }}
          />
        ))}
      </div>
    </Link>
  );
}
