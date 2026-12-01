export default function Header() {
  return (
    <header className="top-header">
      <a className="brand" href="/" aria-label="ResumeIQ home">
        <span className="brand-mark">R</span>
        <span>resume<span className="brand-accent">iq</span></span>
      </a>
      <nav className="header-nav" aria-label="Main navigation">
        <a href="#how-it-works">How it works</a>
        <a href="#roles">Explore roles</a>
      </nav>
      <a className="header-cta" href="#optimizer">Get started <span>↗</span></a>
    </header>
  );
}
