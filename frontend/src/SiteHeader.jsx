import React, { useRef, useState } from 'react';

const reservationAdminPath = '/admin/bookings/booking/';
const djangoOrigin = import.meta.env.VITE_DJANGO_ORIGIN;
const reservationAdminUrl = djangoOrigin
  ? new URL(reservationAdminPath, djangoOrigin).href
  : reservationAdminPath;

export function SiteHeader({ activePage, onBrowseCuisines }) {
  const [openMenu, setOpenMenu] = useState(null);
  const menuButton = useRef(null);
  const accountButton = useRef(null);
  const bookCurrent = activePage === 'booking' ? 'page' : undefined;

  function toggleMenu(menu) {
    setOpenMenu((current) => current === menu ? null : menu);
  }

  function closeMenu() {
    if (!openMenu) return;
    const trigger = openMenu === 'account' ? accountButton : menuButton;
    setOpenMenu(null);
    trigger.current?.focus();
  }

  return (
    <header className="site-header">
      <div className="site-header__content">
        <a className="brand" href="#" onClick={() => setOpenMenu(null)}>ChefDate</a>
        <nav
          className="site-nav"
          aria-label="Main navigation"
          onBlur={(event) => {
            if (!event.currentTarget.contains(event.relatedTarget)) setOpenMenu(null);
          }}
          onKeyDown={(event) => {
            if (event.key === 'Escape') closeMenu();
          }}
        >
          <a className="site-nav__book site-nav__book--mobile" href="#booking" aria-current={bookCurrent}
            onClick={() => setOpenMenu(null)}>
            Book
          </a>
          <button
            ref={menuButton}
            className="site-nav__toggle"
            type="button"
            aria-expanded={openMenu === 'navigation'}
            aria-controls="site-nav-links"
            onClick={() => toggleMenu('navigation')}
          >
            Menu
          </button>
          <ul className="site-nav__links site-nav__dropdown" id="site-nav-links">
            <li className="site-nav__desktop-only"><a href="#" aria-current={activePage === 'home' ? 'page' : undefined}>Home</a></li>
            <li><a href="#/status" aria-current={activePage === 'status' ? 'page' : undefined} onClick={closeMenu}>Booking Status</a></li>
            <li><a href="#/cuisines" aria-current={activePage === 'cuisines' ? 'page' : undefined} onClick={() => { onBrowseCuisines(); closeMenu(); }}>Cuisines</a></li>
            <li className="site-nav__desktop-only"><a className="site-nav__book" href="#booking" aria-current={bookCurrent}>Book</a></li>
          </ul>
          <div className="site-nav__account">
            <button
              ref={accountButton}
              className="site-nav__account-toggle"
              type="button"
              aria-label="Account options"
              aria-expanded={openMenu === 'account'}
              aria-controls="site-account-links"
              onClick={() => toggleMenu('account')}
            >
              <svg viewBox="0 0 24 24" width="21" height="21" fill="none" stroke="currentColor"
                strokeWidth="1.8" strokeLinecap="round" aria-hidden="true" focusable="false">
                <circle cx="12" cy="8" r="3.25" />
                <path d="M5.5 19a6.5 6.5 0 0 1 13 0" />
              </svg>
            </button>
            <ul className="site-nav__dropdown site-nav__account-links" id="site-account-links"
              hidden={openMenu !== 'account'}>
              <li><a href="#/profile" aria-current={activePage === 'profile' ? 'page' : undefined}
                onClick={closeMenu}>Customer Profile</a></li>
              <li><a href={reservationAdminUrl} onClick={closeMenu}>Staff Admin</a></li>
            </ul>
          </div>
        </nav>
      </div>
    </header>
  );
}
