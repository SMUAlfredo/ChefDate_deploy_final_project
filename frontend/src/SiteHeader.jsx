import React from 'react';
import { bookingStatusHref } from './bookings/BookingStatus.jsx';

export function SiteHeader({ viewingStatus }) {
  return (
    <header className="site-header">
      <div className="site-header__content">
        <p className="brand">ChefDate</p>
        <nav className="site-nav" aria-label="Main navigation">
          <ul>
            <li><a href="#booking" aria-current={viewingStatus ? undefined : 'location'}>Book</a></li>
            <li>Profile <small>Unavailable</small></li>
            <li><a href={bookingStatusHref} aria-current={viewingStatus ? 'location' : undefined}>Booking Status</a></li>
          </ul>
        </nav>
      </div>
    </header>
  );
}
