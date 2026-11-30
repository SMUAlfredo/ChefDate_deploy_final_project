import React from 'react';
import { bookingStatusHref } from './bookings/BookingStatus.jsx';

export function SiteHeader({ viewingHome, viewingBooking, viewingStatus }) {
  return (
    <header className="site-header">
      <div className="site-header__content">
        <p className="brand">ChefDate</p>
        <nav className="site-nav" aria-label="Main navigation">
          <ul>
            <li><a href="#/" aria-current={viewingHome ? 'location' : undefined}>Home</a></li>
            <li><a href="#booking" aria-current={viewingBooking ? 'location' : undefined}>Book</a></li>
            <li>Profile <small>Unavailable</small></li>
            <li><a href={bookingStatusHref} aria-current={viewingStatus ? 'location' : undefined}>Booking Status</a></li>
          </ul>
        </nav>
      </div>
    </header>
  );
}
