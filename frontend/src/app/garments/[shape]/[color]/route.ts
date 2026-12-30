import { COLOR_CODES } from "@/lib/display";

// Draws a simple picture of a garment, such as /garments/jeans/blue.
// The demo store has no photos. When it does, the product_images table can point to those instead.

const SHAPES: Record<string, string> = {
  "t-shirts": `
    <path d="M70 34 L36 52 L18 92 L46 104 L56 88 V190 H144 V88 L154 104 L182 92 L164 52 L130 34 C122 50 78 50 70 34Z"/>
    <path class="line" d="M70 34 C76 58 124 58 130 34 M56 88 V70 M144 88 V70"/>`,
  shirts: `
    <path d="M74 30 L38 48 L18 150 L42 156 L56 96 V194 H144 V96 L158 156 L182 150 L162 48 L126 30 L100 46Z"/>
    <path class="line" d="M74 30 L82 60 L100 46 L118 60 L126 30 M100 46 V194 M56 96 V72 M144 96 V72 M114 84 H132 V104 H114Z"/>
    <path class="dots" d="M106 72 V180"/>`,
  sweaters: `
    <path d="M72 34 L38 50 L16 156 L42 164 L56 104 V188 H144 V104 L158 164 L184 156 L162 50 L128 34 C118 46 82 46 72 34Z"/>
    <path class="line" d="M72 34 C80 56 120 56 128 34 M56 176 H144 M19 143 L45 151 M181 143 L155 151 M56 104 V76 M144 104 V76 M80 66 V176 M100 66 V176 M120 66 V176"/>`,
  hoodies: `
    <path d="M70 44 L38 58 L16 160 L42 168 L56 108 V192 H144 V108 L158 168 L184 160 L162 58 L130 44 C134 12 66 12 70 44Z"/>
    <path class="line" d="M70 44 C76 70 124 70 130 44 M76 46 C82 26 118 26 124 46 M90 62 V92 M110 62 V92 M72 172 L82 134 H118 L128 172Z M56 182 H144 M56 108 V80 M144 108 V80"/>`,
  jackets: `
    <path d="M72 32 L36 50 L16 160 L44 168 L56 106 V198 H144 V106 L156 168 L184 160 L164 50 L128 32 L100 40Z"/>
    <path class="line" d="M72 32 L78 76 L100 40 L122 76 L128 32 M100 40 V198 M64 150 H88 M112 150 H136 M56 106 V78 M144 106 V78 M66 100 H88 V120 H66Z M112 100 H134 V120 H112Z"/>`,
  jeans: `
    <path d="M58 26 H142 L156 200 H112 L100 84 L88 200 H44Z"/>
    <path class="line" d="M57 40 H143 M100 40 V84 M60 62 C76 62 82 54 82 40 M140 62 C124 62 118 54 118 40 M100 70 C110 68 112 58 112 40 M46 188 H89 M154 188 H111"/>`,
  pants: `
    <path d="M60 26 H140 L148 200 H110 L100 88 L90 200 H52Z"/>
    <path class="line" d="M60 38 H140 M100 38 V88 M66 38 L60 64 M134 38 L140 64 M76 44 L71 200 M124 44 L129 200"/>`,
  shorts: `
    <path d="M54 50 H146 L164 148 H108 L100 106 L92 148 H36Z"/>
    <path class="line" d="M52 64 H148 M100 64 V106 M62 64 L50 92 M138 64 L150 92 M38 138 H94 M162 138 H106 M92 64 V84 M108 64 V84"/>`,
  skirts: `
    <path d="M66 42 H134 L170 172 H30Z"/>
    <path class="line" d="M63 56 H137 M78 56 L58 172 M92 56 L86 172 M108 56 L114 172 M122 56 L142 172"/>`,
  dresses: `
    <path d="M76 24 L66 28 L62 66 L72 98 L38 196 H162 L128 98 L138 66 L134 28 L124 24 C122 54 78 54 76 24Z"/>
    <path class="line" d="M72 98 H128 M86 98 L76 196 M100 98 V196 M114 98 L124 196"/>`,
};

export async function GET(_request: Request, { params }: RouteContext<"/garments/[shape]/[color]">) {
  const { shape, color } = await params;
  // Object.hasOwn accepts only names from our own lists, so nothing else reaches the picture.
  if (!Object.hasOwn(SHAPES, shape) || !Object.hasOwn(COLOR_CODES, color)) {
    return new Response("Picture not found", { status: 404 });
  }

  const line = color === "black" || color === "navy" ? "#ffffff66" : "#1d273866";
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 220">
    <style>
      path { fill: ${COLOR_CODES[color]}; stroke: #1d2738; stroke-width: 2.5; stroke-linejoin: round; stroke-linecap: round; }
      .line { fill: none; stroke: ${line}; stroke-width: 2; }
      .dots { fill: none; stroke: ${line}; stroke-width: 4; stroke-dasharray: 0 18; }
    </style>${SHAPES[shape]}
  </svg>`;
  return new Response(svg, {
    headers: {
      "Content-Type": "image/svg+xml",
      "Cache-Control": "public, max-age=86400",
      "X-Content-Type-Options": "nosniff",
    },
  });
}
