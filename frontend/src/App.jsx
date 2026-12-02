import React, { useEffect, useState, useSyncExternalStore } from 'react';
import { AccountPage } from './accounts/AccountPage.jsx';
import { SiteHeader } from './SiteHeader.jsx';
import { HomePage } from './HomePage.jsx';
import { BookingForm } from './bookings/BookingForm.jsx';
import { CuisinesPage } from './cuisines/CuisinesPage.jsx';

const cuisinesHash = '#/cuisines';

function subscribeToNavigation(onChange) {
  window.addEventListener('hashchange', onChange);
  return () => window.removeEventListener('hashchange', onChange);
}

function getLocationHash() {
  return window.location.hash;
}

export function App() {
  const hash = useSyncExternalStore(subscribeToNavigation, getLocationHash);
  const cuisineSlug = hash.startsWith(`${cuisinesHash}/`) ? hash.slice(cuisinesHash.length + 1) : '';
  const browsingCuisines = hash === cuisinesHash || Boolean(cuisineSlug);
  const browsingBooking = hash === '#booking';
  const browsingStatus = hash === '#/status';
  const browsingAccount = hash === '#/profile' || browsingStatus;
  const browsingHome = !browsingCuisines && !browsingBooking && !browsingAccount;
  const activePage = browsingHome ? 'home' : browsingCuisines ? 'cuisines' : browsingAccount ? (browsingStatus ? 'status' : 'profile') : 'booking';
  const [preferences, setPreferences] = useState(null);
  const [cuisineReturnHref, setCuisineReturnHref] = useState('#');

  useEffect(() => {
    if (!browsingCuisines) setCuisineReturnHref('#');
  }, [browsingCuisines]);

  function openCuisines(returnHref) {
    setCuisineReturnHref(returnHref);
    window.location.hash = cuisinesHash;
  }

  function openCuisine(cuisine) {
    setPreferences((current) => current?.cuisine.slug === cuisine.slug ? current : { cuisine, chef: null });
    window.location.hash = `${cuisinesHash}/${cuisine.slug}`;
  }

  function selectChef(cuisine, chef) {
    setPreferences({ cuisine, chef: chef && { slug: chef.slug, name: chef.name } });
    window.location.hash = '#booking';
  }

  function openBooking() {
    window.location.hash = '#booking';
  }

  return (
    <>
      <SiteHeader activePage={activePage} onBrowseCuisines={() => setCuisineReturnHref(browsingBooking ? '#booking' : '#')} />
      {browsingHome && <HomePage onBrowseCuisines={() => openCuisines('#')} onBook={openBooking} />}
      <BookingForm
        hidden={!browsingBooking}
        preferredCuisine={preferences?.cuisine.name ?? ''}
        preferredChef={preferences?.chef}
        onBrowseCuisines={() => openCuisines('#booking')}
        onClearCuisine={() => setPreferences(null)}
      />
      {browsingAccount && <AccountPage statusPage={browsingStatus} />}
      {browsingCuisines && (
        <CuisinesPage cuisineSlug={cuisineSlug} returnHref={cuisineReturnHref} onOpenCuisine={openCuisine} onSelectChef={selectChef} />
      )}
    </>
  );
}
