export default function AppFrame({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <div className="ehr-app">
      <header className="ehr-topbar">
        <div className="ehr-brand" aria-label="Folium Agents">
          <span className="brand-mark">
            <Image
              src="/logo-icon.png"
              alt=""
              width={24}
              height={28}
              style={{ height: "auto" }}
            />
          </span>
          <span className="brand-copy">
            <strong>Folium Agents</strong>
          </span>
        </div>
        <div className="topbar-user">
          <span className="user-avatar" aria-hidden="true">
            S
          </span>
          <span>Demo workspace</span>
        </div>
      </header>
      <main className="page-content">{children}</main>
      <footer className="ehr-footer">
        Folium Agents demo · Synthetic data only · Not for clinical use
      </footer>
    </div>
  );
}
import Image from "next/image";
