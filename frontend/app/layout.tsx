import "./style.css";
export const metadata = {
  title: "RailSaathi AI | Connection planner",
  description: "Plan railway transfers through winter delays.",
};
export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
