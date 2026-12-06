import React, { useState, useSyncExternalStore } from 'react';
import { HomePage } from './HomePage.jsx';
import { SiteHeader } from './SiteHeader.jsx';
import { AccountPage, loginHref, signupHref } from './accounts/AccountPage.jsx';
import { BookingForm } from './bookings/BookingForm.jsx';
import { BookingStatus, bookingStatusHref } from './bookings/BookingStatus.jsx';
import { CuisinesPage } from './cuisines/CuisinesPage.jsx';
import { BookingAdmin } from './staff/BookingAdmin.jsx';
import { bookingAdminHref } from './staff/bookingAdminApi.js';

const cuisinesHash = '#/cuisines';

function subscribeToNavigation(onChange) {
  window.addEventListener('hashchange', onChange);
  return () => window.removeEventListener('hashchange', onChange);
}

function getLocationHash() {
  return window.location.hash;
}

function openCuisines() {
  window.location.hash = cuisinesHash;
}

function openBooking() {
  window.location.hash = '#booking';
}

export function App() {
  const hash = useSyncExternalStore(subscribeToNavigation, getLocationHash);
  const cuisineSlug = hash.startsWith(`${cuisinesHash}/`) ? hash.slice(cuisinesHash.length + 1) : '';
  const browsingCuisines = hash === cuisinesHash || Boolean(cuisineSlug);
  const viewingHome = hash === '' || hash === '#/';
  const viewingStatus = hash === bookingStatusHref;
  const viewingAccount = hash === loginHref || hash === signupHref;
  const viewingAdmin = hash === bookingAdminHref;
  const viewingBooking = !viewingHome && !browsingCuisines && !viewingStatus && !viewingAccount && !viewingAdmin;
  const [preferences, setPreferences] = useState(null);

  function openCuisine(cuisine) {
    setPreferences((current) => current?.cuisine.slug === cuisine.slug ? current : { cuisine, chef: null });
    window.location.hash = `${cuisinesHash}/${cuisine.slug}`;
  }

  function selectChef(cuisine, { slug, name }) {
    setPreferences({ cuisine, chef: { slug, name } });
    openBooking();
  }

  return (
    <>
      <SiteHeader
        viewingHome={viewingHome}
        viewingBooking={viewingBooking}
        viewingStatus={viewingStatus}
        viewingAccount={viewingAccount || viewingAdmin}
      />
      {viewingHome && <HomePage onBrowseCuisines={openCuisines} onBook={openBooking} />}
      <BookingForm
        hidden={!viewingBooking}
        preferredCuisine={preferences?.cuisine.name ?? ''}
        preferredChef={preferences?.chef}
        onBrowseCuisines={openCuisines}
        onClearCuisine={() => setPreferences(null)}
      />
      {browsingCuisines && (
        <CuisinesPage cuisineSlug={cuisineSlug} onOpenCuisine={openCuisine} onSelectChef={selectChef} />
      )}
      {viewingStatus && <BookingStatus />}
      {viewingAccount && <AccountPage key={hash} signingUp={hash === signupHref} />}
      {viewingAdmin && <BookingAdmin />}
    </>
  );
}
// VA
