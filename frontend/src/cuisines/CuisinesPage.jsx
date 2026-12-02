import React, { useEffect, useRef, useState } from 'react';
import { BackLink } from '../BackLink.jsx';
import canadianPhoto from './assets/canadian.jpg';
import frenchPhoto from './assets/french.jpg';
import indianPhoto from './assets/indian.jpg';
import italianPhoto from './assets/italian.jpg';
import mexicanPhoto from './assets/mexican.jpg';
import spanishPhoto from './assets/spanish.jpg';
import { CuisineChefs } from './CuisineChefs.jsx';
import './cuisines.css';

const demoCuisines = [
  { slug: 'canadian', name: 'Canadian', photo: canadianPhoto },
  { slug: 'french', name: 'French', photo: frenchPhoto },
  { slug: 'indian', name: 'Indian', photo: indianPhoto },
  { slug: 'italian', name: 'Italian', photo: italianPhoto },
  { slug: 'mexican', name: 'Mexican', photo: mexicanPhoto },
  { slug: 'spanish', name: 'Spanish', photo: spanishPhoto },
];

function CuisineCard({ slug, name, photo, inLiveCatalog, onOpen }) {
  const [photoUnavailable, setPhotoUnavailable] = useState(false);
  const useCatalogPhoto = inLiveCatalog && !photoUnavailable;

  return (
    <li>
      <button type="button" onClick={() => onOpen({ slug, name })}>
        <img
          src={useCatalogPhoto ? `/api/catalog/photos/${slug}/` : photo}
          onError={useCatalogPhoto ? () => setPhotoUnavailable(true) : undefined}
          alt=""
        />
        <span>{name}</span>
      </button>
    </li>
  );
}

export function CuisinesPage({ cuisineSlug, returnHref, onOpenCuisine, onSelectChef }) {
  const heading = useRef(null);
  const [cuisines, setCuisines] = useState(null);
  const [hasError, setHasError] = useState(false);
  const activeCuisine = demoCuisines.find(({ slug }) => slug === cuisineSlug);
  const loading = cuisines === null && !hasError;

  useEffect(() => heading.current.focus(), [activeCuisine]);

  useEffect(() => {
    const controller = new AbortController();

    async function loadCuisines() {
      try {
        const response = await fetch('/api/catalog/', { signal: controller.signal });
        if (!response.ok) throw new Error('Could not load cuisines');
        const catalog = await response.json();
        setCuisines(new Map(catalog.map(({ slug, chefs }) => [slug, chefs])));
      } catch {
        if (!controller.signal.aborted) setHasError(true);
      }
    }

    loadCuisines();
    return () => controller.abort();
  }, []);

  if (activeCuisine) {
    const { slug, name } = activeCuisine;

    return (
      <main className="page">
        <div className="chef-navigation">
          <BackLink href="#/cuisines">Back to cuisines</BackLink>
          <BackLink href="#booking">Back to booking</BackLink>
        </div>
        <h1 ref={heading} tabIndex={-1}>{name} chefs</h1>
        <CuisineChefs
          chefs={cuisines?.get(slug) ?? []}
          loading={loading}
          unavailable={hasError}
          onSelectChef={(chef) => onSelectChef({ slug, name }, chef)}
        />
        <button type="button" onClick={() => onSelectChef({ slug, name }, null)}>
          Continue without a preferred chef
        </button>
      </main>
    );
  }

  return (
    <main className="page">
      <BackLink href={returnHref}>{returnHref === '#booking' ? 'Back to booking' : 'Back to home'}</BackLink>
      <h1 ref={heading} tabIndex={-1}>Browse cuisines</h1>

      {hasError && <p role="status">The live catalog is unavailable. You can still choose a cuisine.</p>}
      {loading && <p role="status">Loading cuisines…</p>}
      {cuisines?.size === 0 && <p role="status">The live catalog is empty. You can still choose a cuisine.</p>}
      <ul className="cuisine-grid" aria-label="Cuisines">
        {demoCuisines.map((cuisine) => (
          <CuisineCard
            key={cuisine.slug}
            {...cuisine}
            inLiveCatalog={cuisines?.has(cuisine.slug)}
            onOpen={onOpenCuisine}
          />
        ))}
      </ul>
    </main>
  );
}
