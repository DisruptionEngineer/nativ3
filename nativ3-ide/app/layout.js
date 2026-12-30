import { Analytics } from "@vercel/analytics/react";

export const metadata = {
  title: "Nativ3 — relay-role analysis for CNOT circuits",
  description: "Research preview: classify CNOT relay roles and explore the star-vs-chain transfer-matrix model. Relay-free is syntactic, not a fault-isolation guarantee.",
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
        <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@300;400;500;600;700&display=swap" rel="stylesheet" />
        <style>{`
          * { margin: 0; padding: 0; box-sizing: border-box; }
          body { background: #0a0e17; overflow-x: hidden; }
          input[type="range"] { height: 4px; }
          ::-webkit-scrollbar { width: 6px; }
          ::-webkit-scrollbar-track { background: #111827; }
          ::-webkit-scrollbar-thumb { background: #334155; border-radius: 3px; }
        `}</style>
      </head>
      <body>
        {children}
        <Analytics />
      </body>
    </html>
  );
}
