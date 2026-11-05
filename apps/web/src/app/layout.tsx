import type { Metadata } from "next";
import { IBM_Plex_Sans, Literata } from "next/font/google";
import { Suspense } from "react";
import { MainNav } from "@/components/main-nav";
import { SessionBar } from "@/components/session-bar";

import "./globals.css";

// next/font self-hosts these at build time, so readers' browsers never contact Google.
const literata = Literata({
  variable: "--font-literata",
  subsets: ["latin"],
  style: ["normal", "italic"],
});

const plexSans = IBM_Plex_Sans({
  variable: "--font-plex-sans",
  subsets: ["latin"],
  weight: ["400", "500", "600"],
});

export const metadata: Metadata = {
  title: "Intentional Learning",
  description: "Read real sources, discover how ideas connect, and keep what matters.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className={`${literata.variable} ${plexSans.variable} h-full antialiased`}>
      <body className="min-h-full flex flex-col">
        {/* The bar reads the path, which is only known per request. */}
        <Suspense fallback={null}>
          <SessionBar />
        </Suspense>
        {children}
        <Suspense fallback={null}>
          <MainNav />
        </Suspense>
      </body>
    </html>
  );
}
