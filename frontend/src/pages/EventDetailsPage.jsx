import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { ArrowLeft, Calendar, CheckCircle2, MapPin, Tag, Ticket } from "lucide-react";
import api, { extractErrorMessage } from "../api/client";
import { useAuth } from "../context/AuthContext";

export default function EventDetailsPage() {
  const { id } = useParams();
  const { isAuthenticated } = useAuth();
  const navigate = useNavigate();

  const [event, setEvent] = useState(null);
  const [tickets, setTickets] = useState(1);
  const [loading, setLoading] = useState(true);
  const [bookingLoading, setBookingLoading] = useState(false);
  const [error, setError] = useState("");
  const [confirmation, setConfirmation] = useState(null);

  const loadEvent = async () => {
    setLoading(true);
    setError("");
    try {
      const res = await api.get(`/events/${id}`);
      setEvent(res.data);
    } catch (err) {
      setError(extractErrorMessage(err, "Could not load event details."));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadEvent();
  }, [id]);

  if (loading) {
    return (
      <div className="flex min-h-[50vh] items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-indigo-600 border-t-transparent" />
      </div>
    );
  }

  if (!event) {
    return (
      <div className="mx-auto max-w-3xl px-4 py-12 text-center">
        <p className="text-red-600">{error || "Event not found."}</p>
        <Link to="/" className="mt-4 inline-block text-sm font-semibold text-indigo-600">
          ← Back to Events
        </Link>
      </div>
    );
  }

  const eventDate = new Date(event.date_time + (event.date_time.endsWith("Z") ? "" : "Z"));
  const hasStarted = eventDate <= new Date();
  const isSoldOut = event.available_seats <= 0;
  const bookingDisabled = hasStarted || isSoldOut || bookingLoading;
  const totalPrice = (event.price * Math.max(1, tickets)).toFixed(2);

  const handleBook = async (e) => {
    e.preventDefault();
    if (!isAuthenticated) {
      navigate("/login");
      return;
    }

    setError("");
    setConfirmation(null);
    const qty = Number(tickets);
    if (!Number.isInteger(qty) || qty < 1) {
      setError("Ticket quantity must be a whole number of at least 1.");
      return;
    }
    if (qty > event.available_seats) {
      setError(`Only ${event.available_seats} seat(s) are currently available.`);
      return;
    }

    setBookingLoading(true);
    try {
      const res = await api.post(`/events/${event.id}/book`, { tickets: qty });
      setConfirmation(res.data);
      setEvent((prev) => ({ ...prev, available_seats: prev.available_seats - qty }));
    } catch (err) {
      setError(extractErrorMessage(err, "Booking failed."));
    } finally {
      setBookingLoading(false);
    }
  };

  return (
    <div className="mx-auto max-w-4xl px-4 py-8 sm:px-6 lg:px-8">
      <Link to="/" className="mb-6 inline-flex items-center gap-1.5 text-sm font-medium text-slate-600 hover:text-slate-900">
        <ArrowLeft className="h-4 w-4" />
        Back to Events
      </Link>

      <div className="grid grid-cols-1 gap-8 lg:grid-cols-3">
        {/* Event Info */}
        <div className="lg:col-span-2 rounded-2xl border border-slate-200 bg-white p-6 sm:p-8 shadow-sm">
          <div className="flex flex-wrap items-center gap-2">
            <span className="rounded-full bg-indigo-50 px-3 py-1 text-xs font-semibold text-indigo-700">
              {event.category}
            </span>
            <span className="inline-flex items-center gap-1 rounded-full bg-slate-100 px-3 py-1 font-mono text-xs text-slate-600">
              <Tag className="h-3 w-3" />
              {event.event_code}
            </span>
          </div>

          <h1 className="mt-4 text-2xl font-extrabold text-slate-900 sm:text-3xl">{event.name}</h1>

          <div className="mt-5 space-y-3 border-y border-slate-100 py-5 text-sm text-slate-700">
            <div className="flex items-center gap-3">
              <Calendar className="h-5 w-5 text-indigo-600" />
              <span>{eventDate.toLocaleString(undefined, { dateStyle: "full", timeStyle: "short" })}</span>
            </div>
            <div className="flex items-center gap-3">
              <MapPin className="h-5 w-5 text-indigo-600" />
              <span>{event.venue}</span>
            </div>
            <div className="flex items-center gap-3">
              <Ticket className="h-5 w-5 text-indigo-600" />
              <span>
                Available Seats:{" "}
                <strong className={isSoldOut ? "text-red-600" : "text-emerald-600"}>
                  {event.available_seats}
                </strong>
              </span>
            </div>
          </div>

          <div className="mt-5">
            <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-500">About this event</h2>
            <p className="mt-2 text-sm leading-relaxed text-slate-700">
              {event.description || "Join us for this exciting upcoming event. Reserve your seats early!"}
            </p>
          </div>
        </div>

        {/* Booking Panel */}
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm h-fit">
          <h2 className="text-lg font-bold text-slate-900">Book Tickets</h2>
          <p className="mt-1 text-2xl font-extrabold text-indigo-600">
            ₹{event.price.toFixed(2)} <span className="text-xs font-normal text-slate-500">/ ticket</span>
          </p>

          {confirmation && (
            <div className="mt-4 rounded-xl border border-emerald-200 bg-emerald-50 p-4 text-sm text-emerald-800">
              <div className="flex items-center gap-2 font-semibold">
                <CheckCircle2 className="h-5 w-5 text-emerald-600" />
                Booking Confirmed!
              </div>
              <p className="mt-1">
                Booking #{confirmation.id} for {confirmation.tickets} ticket(s) — Total ₹
                {confirmation.total_price.toFixed(2)}.
              </p>
              <Link to="/my-bookings" className="mt-2 inline-block font-semibold text-emerald-700 underline">
                View My Bookings →
              </Link>
            </div>
          )}

          {error && (
            <div className="mt-4 rounded-xl border border-red-200 bg-red-50 p-3 text-sm text-red-700" role="alert">
              {error}
            </div>
          )}

          {hasStarted ? (
            <div className="mt-5 rounded-xl bg-amber-50 border border-amber-200 p-4 text-sm text-amber-800">
              This event has already started. Booking is closed.
            </div>
          ) : isSoldOut ? (
            <div className="mt-5 rounded-xl bg-red-50 border border-red-200 p-4 text-sm text-red-700">
              This event is currently sold out.
            </div>
          ) : null}

          <form onSubmit={handleBook} className="mt-5 space-y-4">
            <div>
              <label htmlFor="tickets" className="mb-1.5 block text-sm font-medium text-slate-700">
                Number of tickets
              </label>
              <input
                id="tickets"
                type="number"
                min={1}
                max={Math.max(1, event.available_seats)}
                step={1}
                disabled={hasStarted || isSoldOut}
                value={tickets}
                onChange={(e) => setTickets(parseInt(e.target.value, 10) || 1)}
                className="w-full rounded-xl border border-slate-300 px-3 py-2.5 text-sm focus:border-indigo-500 focus:outline-none disabled:bg-slate-100"
              />
            </div>

            <div className="flex items-center justify-between rounded-xl bg-slate-50 px-4 py-3 text-sm">
              <span className="font-medium text-slate-600">Total Price</span>
              <span className="text-lg font-bold text-slate-900">₹{totalPrice}</span>
            </div>

            <button
              type="submit"
              disabled={bookingDisabled}
              className="w-full rounded-xl bg-indigo-600 py-3 text-sm font-semibold text-white shadow-sm hover:bg-indigo-700 disabled:cursor-not-allowed disabled:bg-slate-300 transition-colors"
            >
              {bookingLoading
                ? "Confirming..."
                : isSoldOut
                ? "Sold Out"
                : hasStarted
                ? "Event Started"
                : isAuthenticated
                ? "Confirm Booking"
                : "Sign in to Book"}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
