import { Code, TicketFiles, pay } from "./Extras";
import {
  Eye,
  EyeOff,
  Plus,
  Download,
  Sparkles,
  Inbox,
  Wallet,
  LayoutDashboard,
  Users,
  Music2,
  Headphones,
  CircleUserRound,
  BadgeCheck,
  CircleX,
  ArrowUpRight,
} from "lucide-react";
import About from "./About";
import React, { useState as state, useEffect } from "react";
import { createRoot } from "react-dom/client";
import {
  Tickets,
  CalendarDays,
  MapPin,
  ArrowRight,
  Search,
  ChevronLeft,
  ChevronRight,
  Heart,
  CheckCircle,
} from "lucide-react";
const go = (x) => (location.hash = x);
const when = (x) =>
  new Date(x).toLocaleString("en-IN", {
    dateStyle: "medium",
    timeStyle: "short",
    timeZone: "Asia/Kolkata",
  });
const money = (n) =>
  Number(n) ? "₹" + Number(n).toLocaleString("en-IN") : "Free";
async function api(path, data, method = data ? "POST" : "GET", signal) {
  const r = await fetch("/api/" + path, {
    method,
    signal,
    headers: {
      "Content-Type": "application/json",
      ...(sessionStorage.jwt
        ? { Authorization: "Bearer " + sessionStorage.jwt }
        : {}),
    },
    body: data ? JSON.stringify(data) : undefined,
  });
  if (r.status === 204) return;
  const body = await r.json();
  if (!r.ok) {
    if (r.status === 401 && sessionStorage.jwt) {
      sessionStorage.removeItem("jwt");
      location.replace("/#login");
      location.reload();
    }
    throw Error(Object.values(body).flat().join(" "));
  }
  return body;
}
function Photo({ e }) {
  return (
    <div className="photo">
      {e.image && (
        <img src={e.image} alt="" onError={(x) => (x.target.hidden = true)} />
      )}
    </div>
  );
}
function Meta({ e }) {
  return (
    <>
      <p>
        <CalendarDays />
        {when(e.starts)}
      </p>
      <p>
        <MapPin />
        {e.venue}
      </p>
    </>
  );
}

function Spotlight({ page, event }) {
  const info = {
    login: [
      "Stagepass",
      "Your next event",
      "Sign in to see your upcoming events and manage your tickets.",
      "1470229722913-7c0e2dbbafd3",
    ],
    register: [
      "Join Stagepass",
      "Make plans in Bengaluru",
      "Create an account to reserve tickets and keep track of your bookings.",
      "1501386761578-eac5c94b800a",
    ],
    contact: [
      "Stagepass support",
      "How can we help?",
      "For questions about an existing booking, include the booking ID from My bookings.",
      "1489599849927-2ee91cede3ba",
    ],
    book: ["Ticket checkout", event?.title, event?.venue],
    ticket: ["Stagepass tickets", event?.title, event?.venue],
    sent: [
      "Stagepass support",
      "Thanks for reaching out",
      "You can keep exploring events while the team reviews your message.",
      "1489599849927-2ee91cede3ba",
    ],
  }[page];
  return (
    <div className="spotlight">
      <Photo
        e={
          event || {
            image:
              "https://images.unsplash.com/photo-" +
              info[3] +
              "?auto=format&fit=crop&w=1400&q=82",
          }
        }
      />
      <div>
        <small>
          {page === "contact" || page === "sent" ? <Headphones /> : <Tickets />}
          {info[0]}
        </small>
        <h2>{info[1]}</h2>
        <p>{info[2]}</p>
      </div>
    </div>
  );
}
function Empty({ title, copy }) {
  return (
    <div className="empty">
      <Tickets />
      <h3>{title}</h3>
      <p>{copy}</p>
      <a href="#events" className="btn">
        Explore events <ArrowRight />
      </a>
    </div>
  );
}
function Analytics({ stats: s }) {
  const [query, set] = state("");
  const percent = s.bookings ? (100 * s.confirmed) / s.bookings : 0;
  const rows = s.breakdown
    .filter((e) => e.title.toLowerCase().includes(query.trim().toLowerCase()))
    .sort((a, b) => a.available / a.capacity - b.available / b.capacity);
  return (
    <>
      <div className="banner">
        <div>
          <span>STAGEPASS / MANAGEMENT</span>
          <h2>Admin dashboard</h2>
        </div>
        <a className="btn" href="#edit">
          <Plus /> Add event
        </a>
      </div>
      <div className="metrics">
        {[
          [Users, "Registered users", s.users, "users"],
          [Music2, "Total events", s.events, "manage"],
          [CalendarDays, "Upcoming events", s.upcoming, "events"],
          [Tickets, "All bookings", s.bookings, "orders"],
        ].map(([Icon, title, value, url]) => (
          <a key={title} href={"#" + url}>
            <Icon />
            <strong>{value}</strong>
            {title}
          </a>
        ))}
      </div>
      <div className="report">
        <div className="panel">
          <h3>Ticket occupancy</h3>
          <input
            type="search"
            placeholder="Find an event"
            aria-label="Find an event"
            value={query}
            onChange={(e) => set(e.target.value)}
          />
          {!rows.length && <p>No matching events</p>}
          {rows.map((e) => (
            <a className="capacity" href={"#edit/" + e.id} key={e.id}>
              <div>
                <strong>{e.title}</strong>
                <span>
                  {e.capacity - e.available} / {e.capacity}
                </span>
              </div>
              <progress
                aria-label={e.title}
                value={e.capacity - e.available}
                max={e.capacity}
              />
            </a>
          ))}
        </div>
        <div className="panel">
          <h3>Booking status</h3>
          <div className="ring" style={{ "--fill": percent + "%" }}>
            <b>
              {s.bookings}
              <span>Bookings</span>
            </b>
          </div>
          <p>
            <BadgeCheck /> Confirmed <strong>{s.confirmed}</strong>
          </p>
          <p>
            <CircleX /> Cancelled <strong>{s.cancelled}</strong>
          </p>
          <a className="see" href="#orders">
            View all bookings <ArrowRight />
          </a>
        </div>
      </div>
    </>
  );
}
function downloadCSV(rows) {
  const cell = (x) => {
    let value = String(x ?? "");
    return (
      '"' +
      (/^\s*[=+@-]|^[\r\n\t]/.test(value) ? "'" : "") +
      value.replaceAll('"', '""') +
      '"'
    );
  };
  const csv = [
    [
      "Booking ID",
      "Event",
      "Event date",
      "Customer",
      "Tickets",
      "Total INR",
      "Status",
    ],
    ...rows.map((o) => [
      o.id,
      o.details.title,
      o.details.starts,
      o.customer,
      o.quantity,
      o.total,
      o.cancelled ? "Cancelled" : "Confirmed",
    ]),
  ]
    .map((row) => row.map(cell).join(","))
    .join("\r\n");
  const a = document.createElement("a");
  a.href = URL.createObjectURL(
    new Blob(["\uFEFF", csv], { type: "text/csv;charset=utf-8" }),
  );
  a.download = "stagepass-bookings.csv";
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 10000);
}
function BookingTools({ list, team, history, children }) {
  const [q, set] = state(""),
    [status, select] = state("");
  const rows = list.filter(
    (o) =>
      (!status || o.cancelled === (status === "cancelled")) &&
      [o.customer, o.details.title, o.id, o.details.venue]
        .join(" ")
        .toLowerCase()
        .includes(q.trim().toLowerCase()),
  );
  return (
    <>
      <div className="tools">
        <input
          type="search"
          aria-label="Search bookings"
          placeholder={
            team
              ? "Event, customer or booking ID"
              : "Event, venue or booking ID"
          }
          value={q}
          onChange={(e) => set(e.target.value)}
        />
        {(team || history) && (
          <select
            aria-label="Booking status"
            value={status}
            onChange={(e) => select(e.target.value)}
          >
            <option value="">All statuses</option>
            <option value="confirmed">Confirmed</option>
            <option value="cancelled">Cancelled</option>
          </select>
        )}
        {team && (
          <button disabled={!rows.length} onClick={() => downloadCSV(rows)}>
            <Download /> Export CSV
          </button>
        )}
      </div>
      {rows.length ? (
        rows.map(children)
      ) : (
        <p role="status">No bookings match these filters.</p>
      )}
    </>
  );
}
function PasswordInput(props) {
  const [show, toggle] = state(false);
  return (
    <span className="pw">
      <input {...props} type={show ? "text" : "password"} />
      <button
        type="button"
        aria-label={show ? "Hide password" : "Show password"}
        onClick={() => toggle(!show)}
      >
        {show ? <EyeOff /> : <Eye />}
      </button>
    </span>
  );
}
function AccountNav({ user, page }) {
  const items = [
    ["dashboard", "Overview", CircleUserRound],
    ["bookings", "My bookings", Tickets],
    ["history", "History", CalendarDays],
    ["payments", "Payments", Wallet],
  ];
  if (user.is_organizer && !user.is_staff)
    items.push(
      ["manage", "Organizer events", Music2],
      ["assigned", "Event bookings", Users],
    );
  if (user.is_staff)
    items.push(
      ["admin", "Admin dashboard", LayoutDashboard],
      ["manage", "Manage events", Music2],
      ["orders", "All bookings", Tickets],
      ["users", "Users", Users],
      ["inbox", "Support inbox", Inbox],
    );
  return (
    <div className="account">
      <select
        aria-label="Account navigation"
        value={page}
        onChange={(e) => go(e.target.value)}
      >
        {page === "edit" && <option value="edit">Event editor</option>}
        {items.map(([link, title]) => (
          <option key={link} value={link}>
            {title}
          </option>
        ))}
      </select>
      <b>My account</b>
      {items.map(([link, title, Icon], i) => (
        <React.Fragment key={link}>
          {i === 4 && <b>{user.is_staff ? "Administration" : "Organizer"}</b>}
          <a
            key={link}
            href={"#" + link}
            aria-current={page === link ? "page" : undefined}
          >
            <Icon />
            {title}
          </a>
        </React.Fragment>
      ))}
    </div>
  );
}
function Browse({ events, cats, home }) {
  const [index, slide] = state(0),
    [q, search] = state(""),
    [cat, filter] = state(""),
    [sort, sortBy] = state(""),
    [available, only] = state(false),
    [date, setDate] = state(""),
    [period, setPeriod] = state(""),
    [removed, undo] = state(null),
    [saved, save] = state(JSON.parse(localStorage.favs || "[]"));
  const isSaved = location.hash === "#saved";
  const shortlist = events.filter((e) => !isSaved || saved.includes(e.id));
  const next = shortlist
    .filter((e) => e.available > 0)
    .sort((a, b) => Date.parse(a.starts) - Date.parse(b.starts))[0];
  const day = (x) =>
    new Date(new Date(x).getTime() + 19800000).toISOString().slice(0, 10);
  const today = day(Date.now());
  const saturday = (6 - new Date(today).getUTCDay() + 7) % 7;
  function matches(e) {
    const delta = (Date.parse(day(e.starts)) - Date.parse(today)) / 86400000;
    if (period === "weekend")
      return saturday === 6
        ? delta === 0
        : delta === saturday || delta === saturday + 1;
    if (period === "week") return delta >= 0 && delta < 7;
    return !date || day(e.starts) === date;
  }
  function storeSaved(ids) {
    localStorage.favs = JSON.stringify(ids);
    save(ids);
  }
  const hero = events[index % events.length],
    rows = shortlist.filter(
      (e) =>
        (!available || e.available > 0) &&
        (!cat || cat === e.category) &&
        matches(e) &&
        [e.title, e.venue, e.category_name, e.description]
          .join(" ")
          .toLowerCase()
          .includes(q.trim().toLowerCase()),
    );
  if (sort)
    rows.sort((a, b) =>
      sort === "asc"
        ? a.price - b.price
        : sort === "desc"
          ? b.price - a.price
          : Date.parse(a.starts) - Date.parse(b.starts),
    );
  return (
    <>
      {!home && (
        <div className="guide">
          <div>
            <small>{isSaved ? "YOUR SHORTLIST" : "EVENT GUIDE  /  IST"}</small>
            <h1>{isSaved ? "Saved events" : "Explore events"}</h1>
            {isSaved
              ? "Saved in this browser. Book a ticket to reserve your place."
              : "Browse by category, venue or date. All times are in India Standard Time."}
          </div>
          {next ? (
            <a href={"#event/" + next.id}>
              <small>NEXT AVAILABLE</small>
              <strong>
                {next.title} <ArrowRight />
              </strong>
              {when(next.starts)} · {money(next.price)}
            </a>
          ) : (
            isSaved && (
              <a href="#events">
                Find events <ArrowRight />
              </a>
            )
          )}
        </div>
      )}
      {isSaved && removed && (
        <div className="undo" role="status">
          {removed.title} removed{" "}
          <button
            onClick={() => {
              storeSaved([...new Set([...saved, removed.id])]);
              undo(null);
            }}
          >
            Undo
          </button>
        </div>
      )}
      {home && hero && (
        <section>
          <Photo e={hero} />
          <article>
            <small>
              <Sparkles /> Featured event
            </small>
            <h1>{hero.title}</h1>
            <Meta e={hero} />
            <a className="btn" href={"#event/" + hero.id}>
              View event <ArrowRight />
            </a>
          </article>
          <aside>
            <span>
              {index + 1} / {events.length}
            </span>
            <button
              aria-label="Previous event"
              onClick={() => slide((index + events.length - 1) % events.length)}
            >
              <ChevronLeft />
            </button>
            <button
              aria-label="Next event"
              onClick={() => slide((index + 1) % events.length)}
            >
              <ChevronRight />
            </button>
          </aside>
        </section>
      )}
      <div className="row">
        <h2>
          {home ? "Upcoming events" : isSaved ? "Your picks" : "Event listings"}
        </h2>
        <div className="row filters">
          <label>
            <Search />
            <input
              placeholder="Search events or venues"
              value={q}
              onChange={(x) => search(x.target.value)}
            />
          </label>
          <input
            aria-label="Event date"
            type="date"
            value={date}
            onChange={(x) => {
              setPeriod("");
              setDate(x.target.value);
            }}
          />
        </div>
      </div>
      <div className="chips">
        {[{ id: "", name: "All events" }, ...cats].map((c) => (
          <button
            key={c.id}
            className={cat === c.id ? "active" : "soft"}
            onClick={() => filter(c.id)}
          >
            {c.name}
          </button>
        ))}
      </div>
      <div className="sortbar">
        {!home && (
          <select
            aria-label="Quick dates"
            value={period}
            onChange={(e) => {
              setPeriod(e.target.value);
              setDate("");
            }}
          >
            <option value="">{date ? "Custom date" : "All dates"}</option>
            <option value="week">Next 7 days</option>
            <option value="weekend">This weekend</option>
          </select>
        )}
        <strong>
          {rows.length} {rows.length === 1 ? "event" : "events"}
        </strong>
        <label>
          <input
            type="checkbox"
            checked={available}
            onChange={(x) => only(x.target.checked)}
          />{" "}
          Tickets available
        </label>
        <select
          aria-label="Sort events"
          value={sort}
          onChange={(x) => sortBy(x.target.value)}
        >
          <option value="">Sort by</option>
          <option value="date">Soonest first</option>
          <option value="asc">Price low to high</option>
          <option value="desc">Price high to low</option>
        </select>
        {(q || cat || date || period || sort || available) && (
          <button
            onClick={() => {
              search("");
              filter("");
              setDate("");
              setPeriod("");
              sortBy("");
              only(false);
              sortBy("");
              only(false);
            }}
          >
            Clear filters
          </button>
        )}
      </div>
      <div className="grid">
        {rows.map((e) => (
          <div className="card" key={e.id}>
            <a href={"#event/" + e.id}>
              <Photo e={e} />
              <small>{e.category_name}</small>
              <h3>{e.title}</h3>
              <Meta e={e} />
              <div className="row price">
                <strong>{money(e.price)}</strong>
                {e.available ? e.available + " left" : "Sold out"}
              </div>
            </a>
            <button
              aria-label="Toggle saved event"
              aria-pressed={saved.includes(e.id)}
              onClick={() => {
                const n = saved.includes(e.id)
                  ? saved.filter((i) => i !== e.id)
                  : [...saved, e.id];
                storeSaved(n);
                if (isSaved) undo(e);
              }}
            >
              <Heart fill={saved.includes(e.id) ? "#ff6543" : "none"} />
            </button>
          </div>
        ))}
      </div>
      {isSaved && !shortlist.length && events.length > 0 && (
        <div className="suggest">
          <h3>Start your shortlist</h3>
          <p>Choose a heart to save an upcoming event.</p>
          {events.slice(0, 3).map((e) => (
            <div className="line" key={e.id}>
              <Photo e={e} />
              <a href={"#event/" + e.id}>
                <strong>{e.title}</strong>
                <br />
                {when(e.starts)} · {money(e.price)}
              </a>
              <button
                aria-label={"Save " + e.title}
                onClick={() => {
                  storeSaved([...saved, e.id]);
                  undo(null);
                }}
              >
                <Heart />
                Save
              </button>
            </div>
          ))}
        </div>
      )}
      {!rows.length &&
        !(isSaved && !shortlist.length && events.length) &&
        (q || cat || date || period || available ? (
          <div className="empty">
            <Search />
            <h3>No matching events</h3>
            <button
              onClick={() => {
                search("");
                filter("");
                setDate("");
                setPeriod("");
                sortBy("");
                only(false);
              }}
            >
              Clear filters
            </button>
          </div>
        ) : (
          <Empty
            title={
              location.hash === "#saved"
                ? "No saved events yet"
                : "No upcoming events"
            }
            copy={
              location.hash === "#saved"
                ? "Tap the heart on an event to save it here."
                : "Check back for new dates."
            }
          />
        ))}
    </>
  );
}
function App() {
  const [hash, setHash] = state(location.hash),
    [data, set] = state(null),
    [error, fail] = state(""),
    [busy, lock] = state(false),
    [version, reload] = state(0),
    [qty, count] = state(1);
  const publicCatalog = React.useRef(null);
  const profile = React.useRef(null);
  const [page, id] = hash.slice(1).split("/");
  useEffect(() => {
    onhashchange = () => {
      const cached = publicCatalog.current;
      set(!sessionStorage.jwt && cached && cached.until > Date.now() ? cached.value : null);
      setHash(location.hash);
      scrollTo(0, 0);
      fail("");
      count(1);
    };
  }, []);
  useEffect(() => {
    let live = true;
    const controller = new AbortController();
    const get = path => api(path, null, "GET", controller.signal);
    const timer = setTimeout(() => controller.abort(), 18000);
    async function load() {
      const cached = publicCatalog.current;
      if (!sessionStorage.jwt && cached && cached.version === version && cached.until > Date.now()) {
        set(cached.value);
        return;
      }
      publicCatalog.current = null;
      const token = sessionStorage.jwt;
      if (profile.current?.token !== token) profile.current = null;
      if (token && !(profile.current?.until > Date.now())) {
        const fresh = await get("profile/");
        if (!live || token !== sessionStorage.jwt) return;
        profile.current = { token, user: fresh, until: Date.now() + 60000 };
      }
      const user = profile.current?.user;
      const staff = user?.is_staff;
      const managing = (staff || user?.is_organizer) && ["manage", "edit"].includes(page);
      const browse = ["", "events", "saved"].includes(page);
      const catalog = browse || ["about", "event", "book"].includes(page);
      const allOrders = (staff && page === "orders") || (user?.is_organizer && page === "assigned");
      const myOrders = ["dashboard", "history", "bookings", "ticket"].includes(page);
      const [events, cats, orders, stats, users, records] = await Promise.all([
        managing ? get("events/?all=1") : catalog ? get("events/") : [],
        browse || managing ? get("categories/") : [],
        user && (myOrders || allOrders) ? get(allOrders ? "bookings/?all=1" : "bookings/") : [],
        staff && page === "admin" ? get("stats/") : null,
        staff && ["users", "edit"].includes(page) ? get("users/") : [],
        staff && page === "inbox" ? get("messages/") :
          user && page === "payments" ? get("payments/") : [],
      ]);
      if (!live) return;
      const value = { user, events, cats, orders, stats, users, records };
      if (browse && !user && !sessionStorage.jwt) {
        publicCatalog.current = { value, version, until: Date.now() + 30000 };
      }
      set(value);
    }
    load().catch((e) => {
      if (live) fail(controller.signal.aborted ? "This page took too long to load." : e.message);
    }).finally(() => clearTimeout(timer));
    return () => { live = false; clearTimeout(timer); controller.abort(); };
  }, [hash, version]);
  const run = async (fn) => {
    if (busy) return;
    lock(true);
    fail("");
    try {
      await fn();
      reload((v) => v + 1);
    } catch (e) {
      fail(e.message);
      scrollTo(0, 0);
    } finally {
      lock(false);
    }
  };
  const form = (fn) => (x) => {
    x.preventDefault();
    const fields = Object.fromEntries(new FormData(x.target));
    run(() => fn(fields));
  };
  const {
      user,
      events = [],
      cats = [],
      orders = [],
      stats,
      users = [],
    } = data || { user: sessionStorage.jwt && profile.current?.token === sessionStorage.jwt ? profile.current.user : null },
    staff = user?.is_staff,
    manager = staff || user?.is_organizer;
  const e = events.find((x) => x.id == id),
    b = orders.find((x) => x.id === id);
  const upcoming = (o) =>
    !o.cancelled && Date.parse(o.details.starts) > Date.now();
  function content() {
    if (!data && !["about", "contact", "login", "register", "reset"].includes(page)) return error
      ? <button onClick={() => { fail(""); reload(v => v + 1); }}>Try again</button>
      : <p role="status">Loading {page || "events"}…</p>;
    if (["", "events", "saved"].includes(page))
      return <Browse key={page} {...data} home={!page} />;
    if (page === "about") return <About events={events} />;
    if (page === "contact")
      return (
        <form
          onSubmit={form(async (d) => {
            const { topic, booking, body, ...contact } = d;
            if (!body.trim()) throw Error("Please describe your question.");
            await api("messages/", {
              ...contact,
              body:
                "[" +
                topic +
                "] " +
                (booking.trim() ? "Booking " + booking.trim() + "\n" : "") +
                body.trim(),
            });
            go("sent");
          })}
        >
          <h2>Contact us</h2>
          <p>Send a message to the Stagepass team.</p>
          <label>
            Name
            <input
              required
              name="name"
              autoComplete="name"
              placeholder="Your name"
              maxLength={100}
              defaultValue={user?.username}
            />
          </label>
          <label>
            Email
            <input
              required
              name="email" autoComplete="email"
              placeholder="you@example.com"
              type="email"
              defaultValue={user?.email}
            />
          </label>
          <label>
            Topic
            <select name="topic">
              {[
                "General question",
                "Tickets and bookings",
                "Cancellation and payment",
                "Account access",
                "Organizing an event",
                "Feedback",
              ].map((t) => (
                <option key={t}>{t}</option>
              ))}
            </select>
          </label>
          <label>
            Booking ID (optional)
            <input
              name="booking"
              maxLength={40}
              placeholder="From your confirmation"
            />
          </label>
          <label>
            Message
            <textarea
              name="body"
              required
              maxLength={1900}
              rows={6}
              placeholder="How can we help?"
            />
          </label>
          <small>Keep passwords, OTPs and card numbers private.</small>
          <button disabled={busy}>
            Send message <ArrowRight />
          </button>
        </form>
      );
    if (page === "sent")
      return (
        <main>
          <CheckCircle />
          <h2>Message received</h2>Your message is in the support inbox.
          <p>
            <a
              aria-current={page === "events" ? "page" : undefined}
              href="#events"
            >
              Explore events
            </a>
          </p>
        </main>
      );
    if (staff && page === "inbox")
      return (
        <>
          <h2>Support inbox</h2>
          {!data.records.length && (
            <div className="empty">
              <Inbox />
              <h3>No messages yet</h3>
              <p>New support requests will appear here.</p>
            </div>
          )}
          {data.records.map((m) => (
            <div className="line" key={m.id}>
              <strong>{m.name}</strong>
              <a
                href={
                  "mailto:" + encodeURIComponent(m.email).replace("%40", "@")
                }
              >
                {m.email}
              </a>
              {when(m.created)}
              {m.resolved ? (
                "Resolved"
              ) : (
                <button
                  onClick={() =>
                    run(() => api("messages/" + m.id + "/resolve/", {}))
                  }
                >
                  Mark resolved
                </button>
              )}
              <div style={{ width: "100%", whiteSpace: "pre-wrap" }}>
                {m.body}
              </div>
            </div>
          ))}
        </>
      );
    if (user && page === "payments")
      return (
        <>
          <h2>Test payments</h2>
          <p>No real money is transferred.</p>
          {!data.records.length && (
            <Empty
              title="No payments yet"
              copy="Your simulated transactions will appear here."
            />
          )}
          {data.records.map((r) => (
            <div key={r.reference} className="line">
              <strong className={"status " + r.status}>{r.status}</strong>
              {money(r.amount)} · {when(r.created)} <code>{r.reference}</code>
              {r.booking && <a href={"#ticket/" + r.booking}>View booking</a>}
            </div>
          ))}
        </>
      );

    if (page === "event" && e)
      return (
        <div className="split">
          <Photo e={e} />
          <main>
            <small>{e.category_name}</small>
            <h2>{e.title}</h2>
            <Meta e={e} />
            <p>{e.description}</p>
            <h3>
              {money(e.price)} · {e.available} available
            </h3>
            {e.available > 0 && (
              <a className="btn" href={(user ? "#book/" : "#login/") + id}>
                Book tickets <ArrowRight />
              </a>
            )}
          </main>
        </div>
      );
    if (page === "reset")
      return (
        <form
          onSubmit={form(async (d) => {
            await api("reset/", d);
            sessionStorage.removeItem("jwt");
            go("changed");
          })}
        >
          <h2>Reset password</h2>
          <label>
            Email
            <input type="email" name="email" autoComplete="email" required />
          </label>
          <Code key="reset" api={api} purpose="reset" />
          <label>
            New password
            <PasswordInput
              name="password"
              autoComplete="new-password"
              required
              minLength={8}
            />
          </label>
          <button disabled={busy}>Change password</button>
          <a href="#login">Back to login</a>
        </form>
      );
    if (page === "changed")
      return (
        <main>
          <h2>Password updated</h2>
          <a className="btn" href="#login">
            Log in
          </a>
        </main>
      );
    if (!user || ["login", "register"].includes(page)) {
      const signup = page === "register";
      return (
        <form
          onSubmit={form(async (d) => {
            if (signup) await api("register/", d);
            delete d.code;
            sessionStorage.jwt = (await api("login/", d)).access;
            go(id ? "book/" + id : "dashboard");
          })}
        >
          <h2>{signup ? "Create account" : "Welcome back"}</h2>
          <label>
            Username
            <input
              name="username"
              placeholder="Enter your username"
              autoComplete="username"
              required
            />
          </label>
          {signup && (
            <>
              <label>
                Email
                <input
                  name="email" autoComplete="email"
                  placeholder="you@example.com"
                  type="email"
                  required
                />
              </label>
            </>
          )}
          <label>
            Password
            <PasswordInput
              placeholder={
                signup ? "At least 8 characters" : "Enter your password"
              }
              autoComplete={signup ? "new-password" : "current-password"}
              name="password"
              required
            />
          </label>
          {signup ? (
            <Code key="register" api={api} purpose="register" />
          ) : (
            <a href="#reset">Forgot password?</a>
          )}
          <button disabled={busy}>{signup ? "Register" : "Log in"}</button>
          <a href={(signup ? "#login" : "#register") + (id ? "/" + id : "")}>
            {signup ? "Already registered? Log in" : "Create an account"}
          </a>
        </form>
      );
    }
    if (page === "book" && e)
      return (
        <form
          onSubmit={form(async (d) => {
            if (d.result === "gateway") {
              const order = await pay(api, e.id, qty);
              go("ticket/" + order.id);
              return;
            }
            const failed = d.result === "failed";
            const o = await api(failed ? "bookings/decline/" : "bookings/", {
              event: e.id,
              quantity: qty,
            });
            if (failed)
              throw Error(
                "Payment failed (simulation). No tickets reserved. Reference " +
                  o.reference +
                  ". Choose Success to try again.",
              );
            go("ticket/" + o.id);
          })}
        >
          <h2>Review booking</h2>
          <Meta e={e} />
          <label>
            Tickets ({money(e.price)} each)
            <input
              required
              type="number"
              min="1"
              max={e.available}
              value={qty}
              onChange={(x) => count(x.target.value)}
            />
          </label>
          <h3 className="total">
            Total <strong>{money(qty * e.price)}</strong>
          </h3>
          <label>
            Payment method
            <select name="result">
              <option value="success">Simulation · Success</option>
              <option value="failed">Simulation · Failure</option>
              {Number(e.price) > 0 && (
                <option
                  value="gateway"
                  disabled={document.body.dataset.gateway !== "yes"}
                >
                  Razorpay ·{" "}
                  {document.body.dataset.gateway === "yes"
                    ? "Test checkout"
                    : "Test keys required"}
                </option>
              )}
            </select>
          </label>
          No money will be charged. Cancel before the event starts.
          <button disabled={busy}>Confirm booking</button>
        </form>
      );
    if (page === "ticket" && b)
      return (
        <main>
          {b.cancelled ? <CircleX className="cancelled" /> : <BadgeCheck />}
          <h2>{b.cancelled ? "Booking cancelled" : "Booking confirmed"}</h2>
          <h3>{b.details.title}</h3>
          {!b.cancelled && <TicketFiles key={b.id} id={b.id} />}
          <Meta e={b.details} />
          <p>
            {b.quantity} ticket{b.quantity === 1 ? "" : "s"} · {money(b.total)}{" "}
            · {b.customer}
          </p>
          <div className="reference">
            Booking ID <code>{b.id}</code>
          </div>
          {b.payment && (
            <>
              <p>
                {b.payment.gateway_id ? "Razorpay test" : "Simulated payment"} ·{" "}
                {b.payment.status}
              </p>
              <code>{b.payment.reference}</code>
            </>
          )}
          <p>Booked {when(b.created)}</p>
          {upcoming(b) && (
            <button
              disabled={busy}
              onClick={() =>
                confirm("Cancel all tickets in this booking?") &&
                run(() => api("bookings/" + id + "/cancel/", {}))
              }
            >
              Cancel booking
            </button>
          )}{" "}
          <a href="#bookings">My bookings</a>
        </main>
      );
    if (
      ["dashboard", "bookings", "history"].includes(page) ||
      (staff && page === "orders") ||
      (user.is_organizer && page === "assigned")
    ) {
      const list = orders.filter(
        (o) =>
          ["orders", "assigned"].includes(page) ||
          (page === "history" ? !upcoming(o) : upcoming(o)),
      );
      if (page === "dashboard")
        list.sort(
          (a, b) => Date.parse(a.details.starts) - Date.parse(b.details.starts),
        );
      return (
        <>
          <h2>
            {
              {
                dashboard: "Hello, " + user.username,
                bookings: "My bookings",
                assigned: "Event bookings",
                history: "Booking history",
                orders: "All bookings",
              }[page]
            }
          </h2>
          {page === "dashboard" && (
            <>
              <p>{user.email}</p>
              <div className="summary">
                <a href="#bookings">
                  <CalendarDays />
                  Upcoming bookings<strong>{list.length}</strong>
                </a>
                <a href="#bookings">
                  <Tickets />
                  Reserved tickets
                  <strong>{list.reduce((n, o) => n + o.quantity, 0)}</strong>
                </a>
                <a href="#history">
                  <Wallet />
                  Past or cancelled
                  <strong>{orders.length - list.length}</strong>
                </a>
              </div>
              {list.length > 0 && (
                <div className="banner">
                  <div>
                    <span>UP NEXT</span>
                    <h2>{list[0].details.title}</h2>
                    {when(list[0].details.starts)}
                  </div>
                  <a className="btn" href={"#ticket/" + list[0].id}>
                    <Tickets />
                    View ticket
                  </a>
                </div>
              )}
              <h3>Upcoming bookings</h3>
            </>
          )}
          {!list.length && (
            <Empty
              title="No bookings yet"
              copy="Browse upcoming events to find your next outing."
            />
          )}
          {list.length > 0 && (
            <BookingTools
              key={page}
              list={list}
              team={["assigned", "orders"].includes(page)}
              history={page === "history"}
            >
              {(o) => (
                <a
                  className="line"
                  key={o.id}
                  href={page === "assigned" ? undefined : "#ticket/" + o.id}
                >
                  <Photo e={o.details} />
                  <strong>{o.details.title}</strong>
                  {when(o.details.starts)} · {o.customer} · {o.quantity} ticket
                  {o.quantity === 1 ? "" : "s"} · {money(o.total)}
                  <b className={o.cancelled ? "status failed" : "status"}>
                    {o.cancelled ? "Cancelled" : "Confirmed"}
                  </b>
                  {page !== "assigned" && <ChevronRight />}
                </a>
              )}
            </BookingTools>
          )}
        </>
      );
    }
    if (manager) {
      if (stats) return <Analytics stats={stats} />;
      if (staff && page === "users")
        return (
          <>
            <h2>Registered users</h2>
            {users.map((u) => (
              <div className="line" key={u.id}>
                {u.username} {u.is_staff ? "(staff)" : ""}
                {!u.is_staff && (
                  <button
                    disabled={busy}
                    onClick={() => {
                      if (
                        !u.is_organizer ||
                        confirm(
                          "Remove organizer access and unassign all events?",
                        )
                      )
                        run(() =>
                          api("users/" + u.id + "/organizer/", {
                            enabled: !u.is_organizer,
                          }),
                        );
                    }}
                  >
                    {u.is_organizer ? "Remove organizer" : "Make organizer"}
                  </button>
                )}
                <span>{u.email}</span>
              </div>
            ))}
          </>
        );
      if (page === "manage")
        return (
          <>
            <div className="row">
              <h2>Manage events</h2>
              <a className="btn" href="#edit">
                Add event
              </a>
            </div>
            {events.map((x) => (
              <div className="line" key={x.id}>
                <Photo e={x} />
                <strong>{x.title}</strong>
                {x.available} left
                <b className={x.active ? "status" : "status failed"}>
                  {x.active ? "Active" : "Inactive"}
                </b>
                <a href={"#edit/" + x.id}>Edit</a>
                <button
                  onClick={() =>
                    confirm("Delete event?") &&
                    run(() => api("events/" + x.id + "/", null, "DELETE"))
                  }
                >
                  Delete
                </button>
              </div>
            ))}
            {staff && (
              <>
                <h3>Categories</h3>
                {cats.map((c) => (
                  <div className="line" key={c.id}>
                    {c.name}
                    <button
                      onClick={() => {
                        const name = prompt("Category name", c.name);
                        if (name)
                          run(() =>
                            api("categories/" + c.id + "/", { name }, "PATCH"),
                          );
                      }}
                    >
                      Rename
                    </button>
                    <button
                      onClick={() =>
                        confirm("Delete category?") &&
                        run(() =>
                          api("categories/" + c.id + "/", null, "DELETE"),
                        )
                      }
                    >
                      Delete
                    </button>
                  </div>
                ))}
                <form onSubmit={form((d) => api("categories/", d))}>
                  <input name="name" autoComplete="off" placeholder="New category" required />
                  <button>Add category</button>
                </form>
              </>
            )}
          </>
        );
      if (page === "edit" && (!id || e))
        return (
          <form
            onSubmit={form(async (d) => {
              await api(
                "events/" + (id ? id + "/" : ""),
                {
                  ...d,
                  ...(staff ? { organizer: d.organizer || null } : {}),
                  active: !!d.active,
                },
                id ? "PUT" : "POST",
              );
              go("manage");
            })}
          >
            <h2>{id ? "Edit" : "Add"} event</h2>
            {[
              "title",
              "description",
              "venue",
              "image",
              "starts",
              "price",
              "capacity",
            ].map((k) => (
              <label key={k}>
                {k === "starts"
                  ? "Starts (IST)"
                  : k === "image"
                    ? "Image URL (optional)"
                    : k}
                <input
                  name={k}
                  type={
                    {
                      image: "url",
                      starts: "datetime-local",
                      capacity: "number",
                      price: "number",
                    }[k] || "text"
                  }
                  step={k === "price" ? ".01" : undefined}
                  required={k !== "image"}
                  defaultValue={
                    k === "starts" ? e?.starts.slice(0, 16) : e?.[k]
                  }
                />
              </label>
            ))}
            <label>
              Category
              <select required name="category" defaultValue={e?.category}>
                {cats.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.name}
                  </option>
                ))}
              </select>
            </label>
            <label>
              <input
                type="checkbox"
                defaultChecked={e?.active ?? true}
                name="active"
              />{" "}
              Active
            </label>
            {staff && (
              <label>
                Organizer
                <select name="organizer" defaultValue={e?.organizer || ""}>
                  <option value="">Unassigned</option>
                  {users
                    .filter((u) => u.is_organizer)
                    .map((u) => (
                      <option key={u.id} value={u.id}>
                        {u.username}
                      </option>
                    ))}
                </select>
              </label>
            )}
            <button disabled={busy}>Save event</button>
          </form>
        );
    }
    return (
      <p>
        Page unavailable.{" "}
        <a aria-current={page === "events" ? "page" : undefined} href="#events">
          Browse events
        </a>
      </p>
    );
  }
  const workspace =
    user &&
    [
      "dashboard",
      "bookings",
      "payments",
      "history",
      "assigned",
      "manage",
      "admin",
      "edit",
      "orders",
      "users",
      "inbox",
    ].includes(page);
  return (
    <>
      <header>
        <nav>
          <a className="brand" href="#">
            <Tickets />
            Stagepass
          </a>
          <a
            aria-current={page === "events" ? "page" : undefined}
            href="#events"
          >
            Explore
          </a>
          <a aria-current={page === "saved" ? "page" : undefined} href="#saved">
            Saved
          </a>
          <a aria-current={page === "about" ? "page" : undefined} href="#about">
            About
          </a>
          <a
            aria-current={page === "contact" ? "page" : undefined}
            href="#contact"
          >
            Contact
          </a>
          <span />
          {user ? (
            <>
              <a className="profile" href="#dashboard">
                <CircleUserRound />
                {user.username}
              </a>
              <button
                onClick={() => {
                  sessionStorage.removeItem("jwt");
                  location.replace("/");
                  location.reload();
                }}
              >
                Log out
              </button>
            </>
          ) : (
            <>
              <a
                aria-current={page === "login" ? "page" : undefined}
                href="#login"
              >
                Log in
              </a>
              <a className="btn" href="#register">
                Sign up
              </a>
            </>
          )}
        </nav>
      </header>
      <div className="wrap" data-page={page}>
        <div className={workspace ? "desk" : ""}>
          {workspace && <AccountNav page={page} user={user} />}
          <div className={workspace ? "workspace" : ""}>
            {error && <p role="alert">{error}</p>}
            {(["contact", "login", "register"].includes(page) || (data && page === "sent") ||
              (page === "book" && user && e) ||
              (page === "ticket" && b)) ? (
              <div className="duo">
                <Spotlight
                  page={page}
                  event={
                    page === "book" ? e : page === "ticket" ? b.details : null
                  }
                />
                {content()}
              </div>
            ) : (
              content()
            )}
            {page === "contact" && (
              <div className="help">
                <h2>Quick answers</h2>
                {[
                  [
                    "Where is my QR ticket?",
                    "Sign in, open My bookings and select the event to view your QR code or download a PDF.",
                    "bookings",
                    "My bookings",
                  ],
                  [
                    "Can I cancel a booking?",
                    "Open the ticket before the event starts and choose Cancel booking. Cancelled bookings appear in History.",
                    "history",
                    "View history",
                  ],
                  [
                    "How do I check a payment?",
                    "Open Payments to find the amount, status and reference.",
                    "payments",
                    "Payments",
                  ],
                  [
                    "Where are my saved events?",
                    "Use the browser where you tapped the heart. Only upcoming listings appear here.",
                    "saved",
                    "Saved events",
                  ],
                ].map(([title, copy, url, label]) => (
                  <details key={url}>
                    <summary>{title}</summary>
                    <p>{copy}</p>
                    <a href={"#" + url}>{label} →</a>
                  </details>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
      <footer>
        <div>
          <a className="brand" href="#">
            <Tickets />
            Stagepass
          </a>
          <span>Bengaluru, India</span>
          <a href="#events">Explore events</a>
          <a href="#about">About</a>
          <a href="#contact">
            Contact <ArrowUpRight />
          </a>
        </div>
      </footer>
    </>
  );
}
createRoot(document.getElementById("root")).render(<App />);
