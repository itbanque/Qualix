import type { PropsWithChildren, ReactNode } from "react";
import "./styles.css";

interface AppShellProps extends PropsWithChildren {
  sidebar: ReactNode;
}

export function AppShell({ sidebar, children }: AppShellProps) {
  return (
    <div className="app-shell">
      <aside className="app-shell__sidebar">{sidebar}</aside>
      <main className="app-shell__content">{children}</main>
    </div>
  );
}
