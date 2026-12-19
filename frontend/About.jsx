import React from "react";
import {
  ArrowRight,
  Target,
  Telescope,
  Search,
  Tickets,
  CalendarDays,
  Heart,
  Users,
  Headphones,
} from "lucide-react";

function Picture({ photo, alt }) {
  return (
    <img
      alt={alt}
      src={
        "https://images.unsplash.com/photo-" +
        photo +
        "?auto=format&fit=crop&w=1400&q=82"
      }
      onError={(e) => {
        e.currentTarget.hidden = true;
      }}
    />
  );
}

const steps = [
  [
    "Find an event",
    "Search by name or venue, then filter by category and date.",
  ],
  [
    "Reserve your tickets",
    "Sign in, choose a quantity and review the total. Check the payment method shown at checkout before confirming.",
  ],
  [
    "Download your ticket",
    "Open My bookings to view the QR code or download a PDF ticket.",
  ],
];
const features = [
  [
    Search,
    "Event discovery",
    "Browse concerts, workshops and community events by date or category.",
  ],
  [
    Heart,
    "Saved events",
    "Tap the heart on an event to save it on this device.",
  ],
  [
    Tickets,
    "Booking history",
    "Look up past reservations, cancellations and payment references.",
  ],
  [
    Users,
    "Organizer tools",
    "Organizers can publish events, check remaining capacity and view bookings for their events.",
  ],
];
export default function About({ events }) {
  return (
    <main className="about">
      <div className="ab-hero">
        <Picture
          photo="1501386761578-eac5c94b800a"
          alt="An outdoor festival crowd facing the stage"
        />
        <div>
          <small>
            <span /> ABOUT STAGEPASS
          </small>
          <h1>
            Live events in
            <br />
            <em>Bengaluru.</em>
          </h1>
          <p>
            From a sunrise run in Cubbon Park to an evening of live music,
            Stagepass helps you find local events and reserve your spot.
          </p>
          <a className="btn" href="#events">
            Explore events <ArrowRight />
          </a>
        </div>
      </div>
      <div className="pulse">
        {[
          [events.length, "Upcoming events"],
          [new Set(events.map((e) => e.category)).size, "Categories listed"],
          [new Set(events.map((e) => e.venue)).size, "Venues"],
          [events.filter((e) => e.available > 0).length, "Open for booking"],
        ].map(([n, label]) => (
          <a key={label} href="#events">
            <strong>{n}</strong>
            {label}
          </a>
        ))}
      </div>
      <div className="ab-pair">
        <div>
          <Target />
          <h2>Our Mission</h2>
          <p>
            Make planning a day out simple. See when an event starts, what
            tickets cost and how many places are left before you book.
          </p>
        </div>
        <div>
          <Telescope />
          <h2>Our Vision</h2>
          <p>
            We want people across Bengaluru to discover the artists, teachers
            and community groups bringing their neighbourhoods together.
          </p>
        </div>
      </div>
      <div className="ab-why">
        <div className="ab-photo">
          <Picture
            photo="1552674605-db6ffd4facb5"
            alt="Runners outdoors in the early morning"
          />
        </div>
        <div>
          <h2>Why Choose Us?</h2>
          <h3>
            <Tickets /> Clear prices
          </h3>
          <p>
            See the total for your whole group as you change the ticket
            quantity.
          </p>
          <h3>
            <CalendarDays /> Flexible plans
          </h3>
          <p>
            Cancel a booking any time before the event starts. The tickets
            become available again.
          </p>
          <h3>
            <Headphones /> Booking support
          </h3>
          <p>
            Send your booking ID and question directly to the Stagepass team
            through our contact form.
          </p>
        </div>
      </div>
      <div className="ab-block">
        <h2>How It Works</h2>
        <div className="ab-steps">
          {steps.map(([title, copy], i) => (
            <div key={title}>
              <b>0{i + 1}</b>
              <h3>{title}</h3>
              <p>{copy}</p>
            </div>
          ))}
        </div>
      </div>
      <div className="ab-block">
        <h2>Features &amp; Services</h2>
        <div className="ab-features">
          {features.map(([Icon, title, copy]) => (
            <div key={title}>
              <Icon />
              <h3>{title}</h3>
              <p>{copy}</p>
            </div>
          ))}
        </div>
      </div>
      <div className="ab-contact">
        <h2>Have a question?</h2>
        <a href="#contact" className="btn">
          Contact Us <ArrowRight />
        </a>
      </div>
    </main>
  );
}
