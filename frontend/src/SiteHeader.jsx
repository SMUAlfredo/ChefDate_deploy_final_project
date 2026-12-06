import React from 'react';
import { loginHref } from './accounts/AccountPage.jsx';
import { bookingStatusHref } from './bookings/BookingStatus.jsx';
import { bookingAdminHref } from './staff/bookingAdminApi.js';

export function SiteHeader({ viewingHome, viewingBooking, viewingStatus, viewingAccount, viewingAdmin, canManageBookings }) {
  return (
    <header className="site-header">
      <div className="site-header__content">
        <p className="brand">
          <span className="brand__mark" aria-hidden="true">AAK</span>
          <span>ChefDate</span>
        </p>
        <nav className="site-nav" aria-label="Main navigation">
          <ul>
            {canManageBookings && (
              <li><a href={bookingAdminHref} aria-current={viewingAdmin ? 'location' : undefined}>Admin</a></li>
            )}
            <li><a href="#/" aria-current={viewingHome ? 'location' : undefined}>Home</a></li>
            <li><a href="#booking" aria-current={viewingBooking ? 'location' : undefined}>Book</a></li>
            <li><a href={loginHref} aria-current={viewingAccount ? 'location' : undefined}>Account</a></li>
            <li><a href={bookingStatusHref} aria-current={viewingStatus ? 'location' : undefined}>Booking Status</a></li>
          </ul>
        </nav>
      </div>
    </header>
  );
}
// VA
