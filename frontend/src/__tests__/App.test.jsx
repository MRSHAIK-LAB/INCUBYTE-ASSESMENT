import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";
import api from "../api/client";
import { AuthProvider } from "../context/AuthContext";
import HomePage from "../pages/HomePage";
import EventDetailsPage from "../pages/EventDetailsPage";
import RegisterPage from "../pages/RegisterPage";
import LoginPage from "../pages/LoginPage";
import MyBookingsPage from "../pages/MyBookingsPage";

vi.mock("../api/client", async () => {
  const actual = await vi.importActual("../api/client");
  return {
    ...actual,
    default: {
      get: vi.fn(),
      post: vi.fn(),
      put: vi.fn(),
      delete: vi.fn(),
      interceptors: { request: { use: vi.fn() } },
    },
  };
});

describe("EventPass Frontend", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    localStorage.clear();
  });

  it("renders upcoming events on HomePage", async () => {
    api.get.mockResolvedValueOnce({
      data: [
        {
          id: 1,
          event_code: "EVT-101",
          name: "Craftsmanship Conf",
          venue: "Bengaluru",
          category: "Technology",
          date_time: "2027-01-15T10:00:00",
          price: 500,
          available_seats: 25,
          description: "TDD conference",
        },
      ],
    });

    render(
      <AuthProvider>
        <MemoryRouter>
          <HomePage />
        </MemoryRouter>
      </AuthProvider>
    );

    expect(await screen.findByText("Craftsmanship Conf")).toBeInTheDocument();
    expect(screen.getByText("25 seats left")).toBeInTheDocument();
  });

  it("disables booking button for sold-out events on EventDetailsPage", async () => {
    api.get.mockResolvedValueOnce({
      data: {
        id: 2,
        event_code: "EVT-SOLD",
        name: "Sold Out Concert",
        venue: "Mumbai",
        category: "Music",
        date_time: "2027-02-10T18:00:00",
        price: 1000,
        available_seats: 0,
        description: "Full house",
      },
    });

    render(
      <AuthProvider>
        <MemoryRouter initialEntries={["/events/2"]}>
          <Routes>
            <Route path="/events/:id" element={<EventDetailsPage />} />
          </Routes>
        </MemoryRouter>
      </AuthProvider>
    );

    expect(await screen.findByText("Sold Out Concert")).toBeInTheDocument();
    const btn = screen.getByRole("button", { name: /sold out/i });
    expect(btn).toBeDisabled();
  });

  it("validates password mismatch on RegisterPage", async () => {
    const user = userEvent.setup();
    render(
      <AuthProvider>
        <MemoryRouter>
          <RegisterPage />
        </MemoryRouter>
      </AuthProvider>
    );

    await user.type(screen.getByLabelText(/full name/i), "Test User");
    await user.type(screen.getByLabelText(/email address/i), "test@example.com");
    await user.type(screen.getByLabelText(/^password$/i), "Password123!");
    await user.type(screen.getByLabelText(/confirm password/i), "Different123!");
    await user.click(screen.getByRole("button", { name: /create account/i }));

    expect(await screen.findByRole("alert")).toHaveTextContent(/passwords do not match/i);
    expect(api.post).not.toHaveBeenCalled();
  });

  it("shows error message on failed login", async () => {
    const user = userEvent.setup();
    api.post.mockRejectedValueOnce({
      response: { data: { detail: "Invalid email or password." } },
    });

    render(
      <AuthProvider>
        <MemoryRouter>
          <LoginPage />
        </MemoryRouter>
      </AuthProvider>
    );

    await user.type(screen.getByLabelText(/email address/i), "wrong@example.com");
    await user.type(screen.getByLabelText(/password/i), "wrongpass");
    await user.click(screen.getByRole("button", { name: /sign in/i }));

    expect(await screen.findByRole("alert")).toHaveTextContent(/invalid email or password/i);
  });

  it("displays bookings and cancels an eligible booking on MyBookingsPage", async () => {
    localStorage.setItem("token", "fake-jwt");
    localStorage.setItem("user", JSON.stringify({ id: 1, name: "User", email: "u@example.com", role: "user" }));

    api.get.mockImplementation((url) => {
      if (url === "/auth/me") {
        return Promise.resolve({ data: { id: 1, name: "User", email: "u@example.com", role: "user" } });
      }
      if (url === "/bookings/me") {
        return Promise.resolve({
          data: [
            {
              id: 10,
              user_id: 1,
              event_id: 1,
              tickets: 2,
              total_price: 1000,
              booking_time: "2026-12-13T10:00:00",
              status: "confirmed",
              event: {
                id: 1,
                event_code: "EVT-101",
                name: "Craftsmanship Conf",
                venue: "Bengaluru",
                category: "Technology",
                date_time: "2027-01-15T10:00:00",
                price: 500,
                available_seats: 23,
              },
            },
          ],
        });
      }
      return Promise.resolve({ data: {} });
    });

    api.post.mockResolvedValueOnce({
      data: {
        id: 10,
        user_id: 1,
        event_id: 1,
        tickets: 2,
        total_price: 1000,
        booking_time: "2026-12-13T10:00:00",
        status: "cancelled",
        event: {
          id: 1,
          event_code: "EVT-101",
          name: "Craftsmanship Conf",
          venue: "Bengaluru",
          category: "Technology",
          date_time: "2027-01-15T10:00:00",
          price: 500,
          available_seats: 25,
        },
      },
    });

    const user = userEvent.setup();
    render(
      <AuthProvider>
        <MemoryRouter>
          <MyBookingsPage />
        </MemoryRouter>
      </AuthProvider>
    );

    expect(await screen.findByText("Craftsmanship Conf")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: /cancel booking/i }));

    await waitFor(() => {
      expect(screen.getByText(/cancelled and seats restored/i)).toBeInTheDocument();
    });
  });
});
