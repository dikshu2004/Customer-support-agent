import { useState } from "react";
import { NorthSupportLogo } from "./NorthSupportLogo";

export type AppRoute = "support" | "home" | "shop";

interface NavbarProps {
  activeRoute: AppRoute;
  onNavigate: (route: AppRoute) => void;
  hasActiveSupportSession: boolean;
}

export function Navbar({
  activeRoute,
  onNavigate,
  hasActiveSupportSession,
}: NavbarProps) {
  const [utilityPanel, setUtilityPanel] = useState<"cart" | "account" | null>(
    null
  );
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  function handleNavClick(route: AppRoute) {
    setUtilityPanel(null);
    setMobileMenuOpen(false);
    onNavigate(route);
  }

  function togglePanel(panel: "cart" | "account") {
    setUtilityPanel((current) => (current === panel ? null : panel));
  }

  return (
    <header className="navbar-wrapper">
      <nav className="navbar container" aria-label="Main navigation">
        <a
          href="#/support"
          className="brand-link"
          aria-label="North Electronics Support home"
          onClick={(event) => {
            event.preventDefault();
            handleNavClick("support");
          }}
        >
          <NorthSupportLogo size="sm" showWordmark />
        </a>

        <div className="nav-links-desktop">
          <a
            href="#/support"
            className={`nav-link nav-link-support ${
              activeRoute === "support" ? "is-active" : ""
            }`}
            onClick={(event) => {
              event.preventDefault();
              handleNavClick("support");
            }}
          >
            <span>Customer Support</span>
            {hasActiveSupportSession && (
              <span
                className="session-dot"
                title="Active support session"
                aria-label="Active support session"
              />
            )}
          </a>

          <a
            href="#/home"
            className={`nav-link ${activeRoute === "home" ? "is-active" : ""}`}
            onClick={(event) => {
              event.preventDefault();
              handleNavClick("home");
            }}
          >
            Home
          </a>

          <a
            href="#/shop"
            className={`nav-link ${activeRoute === "shop" ? "is-active" : ""}`}
            onClick={(event) => {
              event.preventDefault();
              handleNavClick("shop");
            }}
          >
            Shop
          </a>
        </div>

        <div className="nav-utilities">
          <div className="utility-anchor">
            <button
              type="button"
              className="icon-button"
              aria-label="Cart"
              aria-expanded={utilityPanel === "cart"}
              onClick={() => togglePanel("cart")}
            >
              <svg
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="1.6"
                strokeLinecap="round"
                strokeLinejoin="round"
                width="18"
                height="18"
                aria-hidden="true"
              >
                <path d="M6 7h12l1 12H5L6 7z" />
                <path d="M9 7V6a3 3 0 0 1 6 0v1" />
              </svg>
            </button>

            {utilityPanel === "cart" && (
              <div className="utility-popover" role="dialog" aria-label="Cart">
                <p className="utility-title">Storefront Preview</p>
                <p className="utility-copy">
                  Online checkout is disabled. Need help with an existing order
                  or payment method?
                </p>
                <button
                  type="button"
                  className="utility-action"
                  onClick={() => handleNavClick("support")}
                >
                  Ask Customer Support
                </button>
              </div>
            )}
          </div>

          <div className="utility-anchor">
            <button
              type="button"
              className="icon-button"
              aria-label="Account"
              aria-expanded={utilityPanel === "account"}
              onClick={() => togglePanel("account")}
            >
              <svg
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="1.6"
                strokeLinecap="round"
                strokeLinejoin="round"
                width="18"
                height="18"
                aria-hidden="true"
              >
                <circle cx="12" cy="8.5" r="3.5" />
                <path d="M5 19.5c1.3-2.6 3.8-4 7-4s5.7 1.4 7 4" />
              </svg>
            </button>

            {utilityPanel === "account" && (
              <div
                className="utility-popover"
                role="dialog"
                aria-label="Account"
              >
                <p className="utility-title">Guest Session</p>
                <p className="utility-copy">
                  You can start or continue a support request without signing
                  in.
                </p>
                <button
                  type="button"
                  className="utility-action"
                  onClick={() => handleNavClick("support")}
                >
                  Go to Support
                </button>
              </div>
            )}
          </div>

          <button
            type="button"
            className="icon-button mobile-menu-toggle"
            aria-label="Toggle navigation menu"
            aria-expanded={mobileMenuOpen}
            onClick={() => setMobileMenuOpen((prev) => !prev)}
          >
            <svg
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="1.6"
              strokeLinecap="round"
              width="19"
              height="19"
              aria-hidden="true"
            >
              {mobileMenuOpen ? (
                <path d="M6 6l12 12M18 6L6 18" />
              ) : (
                <path d="M4 7h16M4 12h16M4 17h16" />
              )}
            </svg>
          </button>
        </div>
      </nav>

      {mobileMenuOpen && (
        <div className="mobile-drawer container">
          <a
            href="#/support"
            className={`mobile-nav-link ${
              activeRoute === "support" ? "is-active" : ""
            }`}
            onClick={(event) => {
              event.preventDefault();
              handleNavClick("support");
            }}
          >
            Customer Support
          </a>
          <a
            href="#/home"
            className={`mobile-nav-link ${
              activeRoute === "home" ? "is-active" : ""
            }`}
            onClick={(event) => {
              event.preventDefault();
              handleNavClick("home");
            }}
          >
            Home
          </a>
          <a
            href="#/shop"
            className={`mobile-nav-link ${
              activeRoute === "shop" ? "is-active" : ""
            }`}
            onClick={(event) => {
              event.preventDefault();
              handleNavClick("shop");
            }}
          >
            Shop
          </a>
        </div>
      )}
    </header>
  );
}
