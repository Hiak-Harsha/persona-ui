import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "PERSONA UI — Personal Design Intelligence",
  description: "Personal UI/UX preference learning, Design DNA extraction, and Personal Design Contract infrastructure.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen antialiased">{children}</body>
    </html>
  );
}
