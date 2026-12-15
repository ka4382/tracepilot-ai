import type { Metadata } from "next";
import "./style.css";
export const metadata: Metadata = {
  title: "TracePilot | Incident operations",
  description: "Investigate TicketFlow incidents with cited evidence.",
};
export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
