import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";

export const metadata: Metadata = {
  title: "CiteRAG",
  description: "Answers with citations, or an honest refusal.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <header className="topbar">
          <span className="brand">CiteRAG</span>
          <nav>
            <Link href="/">Ask</Link>
            <Link href="/eval">Evaluation</Link>
          </nav>
        </header>
        <main>{children}</main>
      </body>
    </html>
  );
}
