"""The made-up catalog. Brands and products are invented."""

from dataclasses import dataclass

from app.models import Audience
from app.sizes import KIDS_SIZES, LETTER_SIZES

MEN, WOMEN, TEENS, KIDS = Audience.MEN, Audience.WOMEN, Audience.YOUNG_ADULTS, Audience.KIDS

MEN_WAIST = ["30x30", "32x30", "32x32", "34x32", "36x34"]
WOMEN_WAIST = ["26x28", "28x30", "30x30", "32x32", "34x32"]
TEEN_WAIST = ["26x30", "28x30", "30x32", "32x32", "34x32"]

# name, slug, parent slug
CATEGORIES = [
    ("Tops", "tops", None),
    ("Bottoms", "bottoms", None),
    ("Dresses", "dresses", None),
    ("Jackets", "jackets", None),
    ("T-Shirts", "t-shirts", "tops"),
    ("Shirts", "shirts", "tops"),
    ("Sweaters", "sweaters", "tops"),
    ("Hoodies", "hoodies", "tops"),
    ("Jeans", "jeans", "bottoms"),
    ("Pants", "pants", "bottoms"),
    ("Shorts", "shorts", "bottoms"),
    ("Skirts", "skirts", "bottoms"),
]


@dataclass
class Style:
    code: str  # the start of every SKU, such as M01
    name: str
    category: str
    audience: Audience
    fabric: str
    price_cents: int
    weight_grams: int
    colors: list[str]
    sizes: list[str]
    description: str


BRANDS = {MEN: "Lakefront", WOMEN: "Wicker & Wool", TEENS: "North Loop", KIDS: "Little Prairie"}

# fmt: off
STYLES = [
    # Men
    Style("M01", "Everyday Crew Tee", "t-shirts", MEN, "Cotton", 1800, 180, ["White", "Black", "Navy"], LETTER_SIZES, "A soft, midweight tee that keeps its shape wash after wash."),
    Style("M02", "Pocket Tee", "t-shirts", MEN, "Cotton", 2200, 190, ["Gray", "Green"], LETTER_SIZES, "A relaxed tee with one chest pocket and a slightly longer hem."),
    Style("M03", "Oxford Shirt", "shirts", MEN, "Cotton", 4800, 300, ["Blue", "White", "Pink"], LETTER_SIZES, "The button-down that works with a tie or with rolled sleeves."),
    Style("M04", "Brushed Flannel Shirt", "shirts", MEN, "Flannel", 5400, 380, ["Red", "Green", "Navy"], LETTER_SIZES, "Brushed on both sides, so it is warm from the first wear."),
    Style("M05", "Harbor Crewneck Sweater", "sweaters", MEN, "Wool", 7800, 480, ["Navy", "Beige"], LETTER_SIZES, "A medium-weight knit with ribbed cuffs that stay put."),
    Style("M06", "Zip Hoodie", "hoodies", MEN, "Fleece", 5800, 560, ["Gray", "Black"], LETTER_SIZES, "Soft inside, sturdy zip outside, with two deep pockets."),
    Style("M07", "Straight Leg Jeans", "jeans", MEN, "Denim", 6400, 720, ["Blue", "Black", "Gray"], MEN_WAIST, "A straight cut with room to move and no stretch."),
    Style("M08", "Slim Chino", "pants", MEN, "Twill", 5600, 520, ["Beige", "Navy", "Green"], MEN_WAIST, "Clean lines and a slim leg, made for long days."),
    Style("M09", "Trail Shorts", "shorts", MEN, "Nylon", 3800, 220, ["Green", "Black"], LETTER_SIZES, "Quick to dry, with a zip pocket for keys."),
    Style("M10", "Lined Winter Parka", "jackets", MEN, "Polyester", 14800, 1400, ["Black", "Navy"], LETTER_SIZES, "Made for a January wait at the bus stop, with a deep hood."),
    # Women
    Style("W01", "Fitted V-Neck Tee", "t-shirts", WOMEN, "Cotton", 1900, 150, ["White", "Black", "Pink"], LETTER_SIZES, "A close fit and a gentle V, long enough to tuck in."),
    Style("W02", "Breezy Button Shirt", "shirts", WOMEN, "Linen", 5200, 220, ["White", "Blue", "Yellow"], LETTER_SIZES, "Light and airy, and better with a few creases."),
    Style("W03", "Cable Knit Sweater", "sweaters", WOMEN, "Wool", 8400, 520, ["Beige", "Red", "Navy"], LETTER_SIZES, "Classic cables and a relaxed body for layering."),
    Style("W04", "Cropped Hoodie", "hoodies", WOMEN, "Fleece", 5200, 450, ["Pink", "Gray"], LETTER_SIZES, "Sits at the waist, with a roomy hood and thumbholes."),
    Style("W05", "High Rise Jeans", "jeans", WOMEN, "Denim", 6800, 640, ["Blue", "Black", "White"], WOMEN_WAIST, "A high waist and a straight leg with a little give."),
    Style("W06", "Wide Leg Pants", "pants", WOMEN, "Linen", 6200, 400, ["Beige", "Black", "Green"], WOMEN_WAIST, "Flowing legs, a flat front and real pockets."),
    Style("W07", "Pleated Midi Skirt", "skirts", WOMEN, "Polyester", 5400, 350, ["Green", "Black", "Beige"], LETTER_SIZES, "Sharp pleats that move well and never need ironing."),
    Style("W08", "Wrap Dress", "dresses", WOMEN, "Viscose", 7200, 330, ["Red", "Navy", "Green"], LETTER_SIZES, "Ties at the side, so the fit is always yours."),
    Style("W09", "Summer Slip Dress", "dresses", WOMEN, "Viscose", 5800, 240, ["Yellow", "Black"], LETTER_SIZES, "Thin straps and a soft drape for warm evenings."),
    Style("W10", "Belted Trench", "jackets", WOMEN, "Cotton", 12800, 980, ["Beige", "Black"], LETTER_SIZES, "Water-resistant, with a belt and a storm flap."),
    # Young adults
    Style("Y01", "Boxy Tee", "t-shirts", TEENS, "Cotton", 1600, 190, ["Black", "White", "Green"], LETTER_SIZES, "Wide, short and heavy. Our most requested fit."),
    Style("Y02", "Striped Long Sleeve", "t-shirts", TEENS, "Cotton", 2400, 220, ["Navy", "Red"], LETTER_SIZES, "Narrow stripes and long cuffs, good alone or underneath."),
    Style("Y03", "Corduroy Overshirt", "shirts", TEENS, "Corduroy", 4600, 460, ["Beige", "Green", "Navy"], LETTER_SIZES, "Thick enough to be a jacket until November."),
    Style("Y04", "Oversized Hoodie", "hoodies", TEENS, "Fleece", 4800, 620, ["Gray", "Black", "Blue"], LETTER_SIZES, "Dropped shoulders, a double hood and one big pocket."),
    Style("Y05", "Baggy Jeans", "jeans", TEENS, "Denim", 5400, 760, ["Blue", "Black", "Gray"], TEEN_WAIST, "Loose from hip to hem, with reinforced knees."),
    Style("Y06", "Cargo Pants", "pants", TEENS, "Twill", 5200, 580, ["Green", "Black", "Beige"], TEEN_WAIST, "Six pockets and an adjustable hem."),
    Style("Y07", "Court Shorts", "shorts", TEENS, "Polyester", 2800, 170, ["Black", "Red", "Blue"], LETTER_SIZES, "Breathable mesh that works on and off the court."),
    Style("Y08", "Pleated Mini Skirt", "skirts", TEENS, "Twill", 3400, 240, ["Gray", "Navy"], LETTER_SIZES, "A neat pleat with shorts built in underneath."),
    Style("Y09", "Denim Jacket", "jackets", TEENS, "Denim", 7200, 820, ["Blue", "Black"], LETTER_SIZES, "Stiff at first, then shaped to you."),
    Style("Y10", "Puffer Jacket", "jackets", TEENS, "Nylon", 8800, 700, ["Black", "Blue", "Yellow"], LETTER_SIZES, "Light, warm and packs into its own pocket."),
    # Kids
    Style("K01", "Dino Tee", "t-shirts", KIDS, "Cotton", 1200, 90, ["Green", "Blue"], KIDS_SIZES, "A friendly dinosaur on soft fabric with no scratchy tag."),
    Style("K02", "Rainbow Tee", "t-shirts", KIDS, "Cotton", 1200, 90, ["White", "Pink"], KIDS_SIZES, "A bright rainbow that survives the washing machine."),
    Style("K03", "Snap Flannel Shirt", "shirts", KIDS, "Flannel", 2600, 180, ["Red", "Blue"], KIDS_SIZES, "Snaps instead of buttons, for small hands."),
    Style("K04", "Cozy Knit Sweater", "sweaters", KIDS, "Cotton", 3000, 240, ["Yellow", "Navy"], KIDS_SIZES, "Soft knit with no itch and a stretchy neck."),
    Style("K05", "Pullover Hoodie", "hoodies", KIDS, "Fleece", 2800, 300, ["Blue", "Gray"], KIDS_SIZES, "Warm fleece with a front pocket for treasures."),
    Style("K06", "Tough Knee Jeans", "jeans", KIDS, "Denim", 3200, 340, ["Blue", "Black"], KIDS_SIZES, "Double fabric at the knees and an adjustable waist."),
    Style("K07", "Pull-On Pants", "pants", KIDS, "Twill", 2600, 260, ["Beige", "Navy"], KIDS_SIZES, "An elastic waist, so getting dressed is quick."),
    Style("K08", "Play Shorts", "shorts", KIDS, "Cotton", 1600, 130, ["Red", "Blue"], KIDS_SIZES, "Easy shorts for the playground and the sprinkler."),
    Style("K09", "Twirl Dress", "dresses", KIDS, "Cotton", 2800, 190, ["Pink", "Yellow"], KIDS_SIZES, "A full skirt that spins, with hidden pockets."),
    Style("K10", "Rain Jacket", "jackets", KIDS, "Nylon", 3800, 310, ["Yellow", "Blue"], KIDS_SIZES, "Waterproof, with taped seams and a snug hood."),
]
# fmt: on

# The starting stock, repeated over the variants. It includes sold-out and nearly sold-out
# items on purpose, so the shop has every kind of stock message to show.
STARTING_STOCK = [14, 8, 22, 3, 11, 0, 17, 25, 9, 1, 12]
