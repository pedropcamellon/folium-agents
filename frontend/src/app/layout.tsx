import type { Metadata } from "next";
import AppFrame from "@/components/app-frame";
import "./globals.css";

export const metadata: Metadata = {
  title: "Folium Agents | Patient Chat",
  description: "Read-only, evidence-grounded chat about the current patient.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>
        <AppFrame>{children}</AppFrame>
      </body>
    </html>
  );
}
