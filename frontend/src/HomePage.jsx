import React from 'react';
import canadianPhoto from './cuisines/assets/canadian.jpg';
import italianPhoto from './cuisines/assets/italian.jpg';
import indianPhoto from './cuisines/assets/indian.jpg';
import './homePage.css';

export function HomePage({ onBrowseCuisines, onBook }) {
  return (
    <main className="home-page">
      <section className="hero" aria-labelledby="hero-title">
        <div className="hero__copy">
          <p className="eyebrow">Private dining, beautifully simple</p>
          <h1 id="hero-title">Your table. Your chef. <em>Your moment.</em></h1>
          <p className="hero__lede">
            Choose a cuisine, meet a private chef, and plan an unforgettable meal at home or wherever you gather.
          </p>
          <div className="hero__actions">
            <button type="button" className="button button--primary" onClick={onBrowseCuisines}>
              Explore cuisines
            </button>
            <button type="button" className="button button--secondary" onClick={onBook}>
              Plan a booking
            </button>
          </div>
        </div>

        <div className="hero__visual" aria-label="A selection of ChefDate dining experiences">
          <div className="hero__image hero__image--main">
            <img src={italianPhoto} alt="Italian cuisine presentation" />
          </div>
          <div className="hero__image hero__image--top">
            <img src={indianPhoto} alt="Indian cuisine presentation" />
          </div>
          <div className="hero__image hero__image--bottom">
            <img src={canadianPhoto} alt="Canadian cuisine presentation" />
          </div>
        </div>
      </section>

      <section className="promise-strip" aria-label="ChefDate benefits">
        <p><strong>18</strong><span>Curated chefs</span></p>
        <p><strong>6</strong><span>Cuisines to explore</span></p>
        <p><strong>1</strong><span>Memorable occasion</span></p>
      </section>

      <section className="how-it-works" aria-labelledby="how-title">
        <header className="section-heading">
          <p className="eyebrow">How it works</p>
          <h2 id="how-title">From craving to celebration</h2>
        </header>
        <ol className="steps">
          <li>
            <span>01</span>
            <h3>Choose your cuisine</h3>
            <p>Browse the menu and discover the flavors that fit your occasion.</p>
          </li>
          <li>
            <span>02</span>
            <h3>Meet your chef</h3>
            <p>Compare experience, availability, ratings, and base pricing.</p>
          </li>
          <li>
            <span>03</span>
            <h3>Set the table</h3>
            <p>Share your event details and request a date for a tailored experience.</p>
          </li>
        </ol>
      </section>

      <section className="home-callout">
        <div>
          <p className="eyebrow">Make it yours</p>
          <h2>Ready to host something special?</h2>
        </div>
        <button type="button" className="button button--light" onClick={onBook}>
          Start a booking
        </button>
      </section>
    </main>
  );
}
