import type { Metadata } from "next";
import { Geist } from "next/font/google";
import Link from "next/link";
import { Suspense } from "react";
import { ApiStatus } from "@/components/ApiStatus";
import { AUDIENCE_NAMES } from "@/lib/display";
import "./globals.css";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: { default: "Clothing Store", template: "%s | Clothing Store" },
  description: "Demo online clothing store",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className={`${geistSans.variable} h-full antialiased`}>
      <body className="flex min-h-full flex-col font-sans">
        <header className="border-b border-line">
          <div className="mx-auto flex max-w-6xl flex-wrap items-center gap-x-8 gap-y-2 px-4 py-4">
            <Link href="/" className="text-xl font-semibold tracking-tight">
              Clothing Store
            </Link>
            <nav aria-label="Shop" className="flex flex-wrap gap-x-5 gap-y-1">
              <Link href="/products" className="hover:underline">
                All
              </Link>
              {Object.entries(AUDIENCE_NAMES).map(([audience, name]) => (
                <Link key={audience} href={`/products?audience=${audience}`} className="hover:underline">
                  {name}
                </Link>
              ))}
            </nav>
          </div>
        </header>

        <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-8">{children}</main>

        <footer className="border-t border-line text-sm text-quiet">
          <div className="mx-auto flex max-w-6xl flex-wrap justify-between gap-2 px-4 py-6">
            <p>A demo store. The clothes and brands are made up, and nothing is for sale.</p>
            <p role="status">
              <Suspense fallback="Checking the API…">
                <ApiStatus />
              </Suspense>
            </p>
          </div>
        </footer>
      </body>
    </html>
  );
}
