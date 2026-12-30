/** A picture of a product. The empty alt text is for pictures that sit next to the product's name. */
export function GarmentImage({ url, alt = "" }: { url: string | null; alt?: string }) {
  return (
    <div className="flex aspect-square items-center justify-center rounded-lg bg-mist p-6">
      {/* The pictures are small drawings, so they don't need Next.js image resizing. */}
      {/* eslint-disable-next-line @next/next/no-img-element */}
      {url && <img src={url} alt={alt} className="h-full w-full object-contain" />}
    </div>
  );
}
