// Self-hosted via next/font: downloaded at build, bundled into the static export.
// The browser only fetches the pair the active theme actually uses.
import {
  Alegreya_Sans,
  Bricolage_Grotesque,
  Cormorant_Garamond,
  Inter,
  Jost,
  Karla,
  Marcellus,
  Nunito_Sans,
  Sora,
  Young_Serif,
} from "next/font/google";

const youngSerif = Young_Serif({ weight: "400", subsets: ["latin"], variable: "--font-young-serif" });
const nunitoSans = Nunito_Sans({ subsets: ["latin"], variable: "--font-nunito-sans" });
const marcellus = Marcellus({ weight: "400", subsets: ["latin"], variable: "--font-marcellus" });
const alegreyaSans = Alegreya_Sans({ weight: ["400", "500", "700"], subsets: ["latin"], variable: "--font-alegreya-sans" });
const cormorant = Cormorant_Garamond({ weight: ["400", "500", "600"], style: ["normal", "italic"], subsets: ["latin"], variable: "--font-cormorant" });
const jost = Jost({ subsets: ["latin"], variable: "--font-jost" });
const sora = Sora({ subsets: ["latin"], variable: "--font-sora" });
const inter = Inter({ subsets: ["latin"], variable: "--font-inter" });
const bricolage = Bricolage_Grotesque({ subsets: ["latin"], variable: "--font-bricolage" });
const karla = Karla({ subsets: ["latin"], variable: "--font-karla" });

export const fontVariables = [
  youngSerif,
  nunitoSans,
  marcellus,
  alegreyaSans,
  cormorant,
  jost,
  sora,
  inter,
  bricolage,
  karla,
]
  .map((f) => f.variable)
  .join(" ");
