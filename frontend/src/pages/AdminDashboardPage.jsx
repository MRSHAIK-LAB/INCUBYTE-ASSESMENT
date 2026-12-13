import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Edit2, Plus, PlusCircle, Trash2 } from "lucide-react";
import api, { extractErrorMessage } from "../api/client";

export default function AdminDashboardPage() {
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [seatInputs, setSeatInputs] = useState({});

  const fetchAllEvents = async () => {
    setLoading(true);
    setError("");
    try {
      const res = await api.get("/events", { params: { include_past: true } });
      setEvents(res.data);
    } catch (err) {
      setError(extractErrorMessage(err, "Failed to load events."));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAllEvents();
  }, []);

  const handleAddSeats = async (eventId) => {
    const seats = parseInt(seatInputs[eventId] || "10", 10);
    if (!Number.isInteger(seats) || seats < 1) {
      setError("Please enter a valid whole number of seats (at least 1).");
      return;
    }
    setError("");
    setSuccess("");
    try {
      const res = await api.post(`/events/${eventId}/add-seats`, { seats });
      setEvents((prev) => prev.map((ev) => (ev.id === eventId ? res.data : ev)));
      setSuccess(`Added ${seats} seats to "${res.data.name}".`);
    } catch (err) {
      setError(extractErrorMessage(err, "Failed to add seats."));
    }
  };

  const handleDelete = async (event) => {
    if (!window.confirm(`Are you sure you want to delete "${event.name}"?`)) {
      return;
    }
    setError("");
    setSuccess("");
    try {
      await api.delete(`/events/${event.id}`);
      setEvents((prev) => prev.filter((ev) => ev.id !== event.id));
      setSuccess(`Deleted event "${event.name}".`);
    } catch (err) {
      setError(extractErrorMessage(err, "Could not delete event."));
    }
  };

  const formatDate = (iso) =>
    new Date(iso + (iso.endsWith("Z") ? "" : "Z")).toLocaleString(undefined, {
      dateStyle: "medium",
      timeStyle: "short",
    });

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <div className="mb-6 flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Admin Dashboard</h1>
          <p className="mt-1 text-sm text-slate-500">Manage events, ticket pricing, and seat inventory</p>
        </div>
        <Link
          to="/admin/events/new"
          className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-indigo-700 transition-colors"
        >
          <Plus className="h-4 w-4" />
          Add New Event
        </Link>
      </div>

      {success && (
        <div className="mb-4 rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-800">
          {success}
        </div>
      )}

      {error && (
        <div className="mb-4 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700" role="alert">
          {error}
        </div>
      )}

      {loading ? (
        <div className="h-48 animate-pulse rounded-2xl border border-slate-200 bg-white" />
      ) : events.length === 0 ? (
        <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-12 text-center">
          <p className="text-sm text-slate-600">No events created yet.</p>
          <Link
            to="/admin/events/new"
            className="mt-3 inline-block rounded-xl bg-indigo-600 px-4 py-2 text-sm font-semibold text-white"
          >
            Create First Event
          </Link>
        </div>
      ) : (
        <div className="overflow-x-auto rounded-2xl border border-slate-200 bg-white shadow-sm">
          <table className="min-w-full divide-y divide-slate-200 text-left text-sm">
            <thead className="bg-slate-50 text-xs font-semibold uppercase tracking-wider text-slate-500">
              <tr>
                <th className="px-4 py-3.5">Code / Event</th>
                <th className="px-4 py-3.5">Category</th>
                <th className="px-4 py-3.5">Date &amp; Venue</th>
                <th className="px-4 py-3.5">Price</th>
                <th className="px-4 py-3.5">Seats</th>
                <th className="px-4 py-3.5">Add Seats</th>
                <th className="px-4 py-3.5 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {events.map((event) => (
                <tr key={event.id} className="hover:bg-slate-50/70">
                  <td className="px-4 py-4">
                    <div className="font-mono text-xs text-slate-400">{event.event_code}</div>
                    <div className="font-semibold text-slate-900">{event.name}</div>
                  </td>
                  <td className="px-4 py-4">
                    <span className="rounded-full bg-indigo-50 px-2.5 py-1 text-xs font-semibold text-indigo-700">
                      {event.category}
                    </span>
                  </td>
                  <td className="px-4 py-4 text-slate-600">
                    <div>{formatDate(event.date_time)}</div>
                    <div className="text-xs text-slate-500">{event.venue}</div>
                  </td>
                  <td className="px-4 py-4 font-semibold text-slate-900">₹{event.price.toFixed(2)}</td>
                  <td className="px-4 py-4">
                    <span
                      className={`font-semibold ${
                        event.available_seats <= 0 ? "text-red-600" : "text-emerald-600"
                      }`}
                    >
                      {event.available_seats}
                    </span>
                  </td>
                  <td className="px-4 py-4">
                    <div className="flex items-center gap-1.5">
                      <input
                        type="number"
                        min={1}
                        aria-label={`Seats to add for ${event.name}`}
                        value={seatInputs[event.id] ?? 10}
                        onChange={(e) => setSeatInputs({ ...seatInputs, [event.id]: e.target.value })}
                        className="w-16 rounded-lg border border-slate-300 px-2 py-1 text-xs"
                      />
                      <button
                        type="button"
                        onClick={() => handleAddSeats(event.id)}
                        className="inline-flex items-center gap-1 rounded-lg bg-emerald-50 px-2.5 py-1 text-xs font-semibold text-emerald-700 hover:bg-emerald-100"
                      >
                        <PlusCircle className="h-3.5 w-3.5" />
                        Add
                      </button>
                    </div>
                  </td>
                  <td className="px-4 py-4 text-right">
                    <div className="inline-flex items-center gap-2">
                      <Link
                        to={`/admin/events/${event.id}/edit`}
                        className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-100"
                      >
                        <Edit2 className="h-3.5 w-3.5" />
                        Edit
                      </Link>
                      <button
                        type="button"
                        onClick={() => handleDelete(event)}
                        className="inline-flex items-center gap-1 rounded-lg border border-red-200 bg-red-50 px-2.5 py-1.5 text-xs font-medium text-red-700 hover:bg-red-100"
                      >
                        <Trash2 className="h-3.5 w-3.5" />
                        Delete
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
