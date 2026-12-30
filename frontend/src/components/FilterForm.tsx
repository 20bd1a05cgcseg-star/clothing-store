import Form from "next/form";
import Link from "next/link";
import type { ReactNode } from "react";
import type { FilterOptions } from "@/lib/api";
import { AUDIENCE_NAMES } from "@/lib/display";

const FIELD = "mt-1 w-full rounded-md border border-quiet bg-white px-3 py-2";

type Props = { options: FilterOptions; filters: Record<string, string> };

/** Pressing "Show results" puts every choice in the page address, so a search can be shared. */
export function FilterForm({ options, filters }: Props) {
  const parents = options.categories.filter((category) => !category.parent_slug);

  return (
    // The key makes a fresh form when the address changes, so "Clear all" empties every field.
    <Form action="/products" key={JSON.stringify(filters)}>
      {/* On a phone, the filters stay folded until this box is ticked. */}
      <input id="show-filters" type="checkbox" className="peer sr-only" />
      <label
        htmlFor="show-filters"
        className="block cursor-pointer rounded-md border border-quiet px-4 py-2 text-center font-medium peer-focus-visible:outline-3 peer-focus-visible:outline-lake lg:hidden"
      >
        Search and filter
      </label>

      <div className="mt-4 hidden space-y-4 peer-checked:block lg:mt-0 lg:block">
        <Field label="Search">
          <input
            name="q"
            type="search"
            maxLength={100}
            defaultValue={filters.q}
            placeholder="blue hoodie"
            className={FIELD}
          />
        </Field>

        <Field label="For">
          <select name="audience" defaultValue={filters.audience ?? ""} className={FIELD}>
            <option value="">Everyone</option>
            {options.audiences.map((audience) => (
              <option key={audience} value={audience}>
                {AUDIENCE_NAMES[audience]}
              </option>
            ))}
          </select>
        </Field>

        <Field label="Type">
          <select name="category" defaultValue={filters.category ?? ""} className={FIELD}>
            <option value="">All types</option>
            {parents.map((parent) => [
              <option key={parent.slug} value={parent.slug}>
                {parent.name}
              </option>,
              ...options.categories
                .filter((category) => category.parent_slug === parent.slug)
                .map((category) => (
                  <option key={category.slug} value={category.slug}>
                    {`\u00a0\u00a0\u00a0${category.name}`}
                  </option>
                )),
            ])}
          </select>
        </Field>

        <Choice name="size" label="Size" all="All sizes" values={options.sizes} filters={filters} />
        <Choice name="color" label="Color" all="All colors" values={options.colors} filters={filters} />
        <Choice name="fabric" label="Fabric" all="All fabrics" values={options.fabrics} filters={filters} />

        <fieldset>
          <legend className="text-sm font-medium">Price in dollars</legend>
          <div className="flex items-center gap-2">
            <PriceBox name="min_price" label="Lowest price" filters={filters} />
            <span className="mt-1">to</span>
            <PriceBox name="max_price" label="Highest price" filters={filters} />
          </div>
        </fieldset>

        <Field label="Sort by">
          <select name="sort" defaultValue={filters.sort ?? "name"} className={FIELD}>
            <option value="name">Name</option>
            <option value="price_low">Price, low to high</option>
            <option value="price_high">Price, high to low</option>
          </select>
        </Field>

        <label className="flex items-center gap-2">
          <input
            name="in_stock"
            type="checkbox"
            value="true"
            defaultChecked={filters.in_stock === "true"}
            className="size-4 accent-lake"
          />
          Only show what is in stock
        </label>

        <button className="w-full cursor-pointer rounded-md bg-ink px-4 py-2.5 font-medium text-white hover:bg-lake">
          Show results
        </button>
        <Link href="/products" className="block text-center text-sm underline">
          Clear all
        </Link>
      </div>
    </Form>
  );
}

function Field({ label, children }: { label: string; children: ReactNode }) {
  return (
    <label className="block">
      <span className="text-sm font-medium">{label}</span>
      {children}
    </label>
  );
}

type ChoiceProps = {
  name: string;
  label: string;
  all: string;
  values: string[];
  filters: Record<string, string>;
};

function Choice({ name, label, all, values, filters }: ChoiceProps) {
  return (
    <Field label={label}>
      <select name={name} defaultValue={filters[name] ?? ""} className={FIELD}>
        <option value="">{all}</option>
        {values.map((value) => (
          <option key={value}>{value}</option>
        ))}
      </select>
    </Field>
  );
}

function PriceBox({ name, label, filters }: Pick<ChoiceProps, "name" | "label" | "filters">) {
  return (
    <input
      name={name}
      type="number"
      min={0}
      max={100000}
      step="0.01"
      aria-label={label}
      defaultValue={filters[name]}
      className={FIELD}
    />
  );
}
