import type { Metadata } from "next";
import { DM_Sans, Manrope } from "next/font/google";
import "./globals.css";
const body = DM_Sans({ subsets: ["latin"], variable: "--font-body" });
const display = Manrope({ subsets: ["latin"], variable: "--font-display" });
export const metadata: Metadata = {
  title: { default: "InclusiHire AI — Inclusive hiring intelligence", template: "%s · InclusiHire AI" },
  description: "Review job descriptions with evidence-led AI assistance. Improve clarity, reduce avoidable barriers and keep human judgement at the centre.",
};
export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body className={body.variable + " " + display.variable}>{children}</body></html>;
}
