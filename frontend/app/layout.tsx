import "./globals.css";

export const metadata = {
  title: "Apollo Searcher",
  description: "Lead search and enrichment workflow"
};

export default function RootLayout({
  children
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
