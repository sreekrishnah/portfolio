import type { Metadata, Viewport } from "next";
import { DM_Sans } from "next/font/google";
import "./globals.css";

const dmSans = DM_Sans({ subsets: ["latin"], weight: ["300", "400", "500", "600", "700"], display: "swap", variable: "--font-dm-sans" });

const title = "Sritharan Kalimuthu | Software Engineer";
const description = "An interactive 3D portfolio village: experience, projects, certifications and achievements of software engineer Sritharan Kalimuthu.";

export const metadata: Metadata = {
  metadataBase: new URL("https://levyforge.netlify.app"),
  title,
  description,
  keywords: ["Software Engineer", "Full Stack Developer", "React", "Next.js", "TypeScript", "AI", "AWS", "Portfolio"],
  authors: [{ name: "Sritharan Kalimuthu", url: "https://levyforge.netlify.app" }],
  openGraph: { type: "website", url: "/", siteName: "Sritharan Kalimuthu", title, description },
  twitter: { card: "summary", title, description },
  verification: { google: "M9MZN7sJiaG8Q123Tu8nTyAo846oa-YM0aYfKczMA4E" },
};

export const viewport: Viewport = { themeColor: "#152a48" };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={dmSans.variable}>
      <body className="font-sans antialiased">{children}</body>
    </html>
  );
}
