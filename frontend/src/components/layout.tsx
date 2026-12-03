import { Link, NavLink, Outlet, useNavigate } from "react-router-dom";
import { useState } from "react";
import { ArrowUpRight, Search, ShoppingBag, House } from "lucide-react";
import { useAuth } from "../hooks/auth";
import { useQuery } from "@tanstack/react-query";
import { send } from "../api/client";
import type { Cart } from "../types";
import { ErrorBox } from "./ui";
export function Layout() {
  const { user, logout } = useAuth();
  const go = useNavigate();
  const bag = useQuery({
    queryKey: ["cart"],
    queryFn: () => send<Cart>("/cart"),
    enabled: !!user,
  });
  const count =
    bag.data?.items.reduce((sum, item) => sum + item.quantity, 0) || 0;
  const [error, setError] = useState<unknown>();
  const [compact, setCompact] = useState(() => {
    try {
      return localStorage.getItem("compact") === "true";
    } catch {
      return false;
    }
  });
  return (
    <div className={compact ? "compact" : ""}>
      <a className="skip" href="#main">
        Skip to content
      </a>
      <section className="announcement" aria-label="Store announcement">
        Make room for a better everyday.{" "}
        <span>
          Find your next favorite <ArrowUpRight size={13} />
        </span>
      </section>
      <header>
        <Link to="/" className="brand">
          <House /> DailyNest
        </Link>
        <nav aria-label="Main navigation">
          <NavLink to="/products">The collection</NavLink>
          <NavLink to="/recommendations">For you</NavLink>
          <NavLink to="/orders">Your orders</NavLink>
        </nav>
        <div className="nav-tools">
          <Link to="/products" aria-label="Search products">
            <Search size={19} />
          </Link>
          <Link to="/cart" aria-label="Shopping bag">
            <ShoppingBag size={19} />
            {count > 0 && <span className="bag-count">{count}</span>}
          </Link>
          {user ? (
            <>
              <Link to="/profile">Hi, {user.first_name}</Link>
              <button
                className="text-button"
                onClick={() => {
                  logout()
                    .then(() => go("/"))
                    .catch(setError);
                }}
              >
                Log out
              </button>
            </>
          ) : (
            <Link to="/login">
              Sign in <ArrowUpRight size={14} />
            </Link>
          )}
        </div>
      </header>
      {error != null && <ErrorBox error={error} />}
      <main id="main">
        <Outlet />
      </main>
      <footer>
        <div>
          <Link to="/" className="brand">
            <House /> DailyNest
          </Link>
          <p>A little more home. A little more you.</p>
        </div>
        <p>
          Everyday essentials for your home, work, and everything between.
          <br />
          Demo checkout · Indian rupees · Thoughtful recommendations
        </p>
        <label className="check">
          <input
            type="checkbox"
            checked={compact}
            onChange={(e) => {
              setCompact(e.target.checked);
              try {
                localStorage.setItem("compact", String(e.target.checked));
              } catch {
                /* Preferences are optional. */
              }
            }}
          />{" "}
          Compact cards
        </label>
      </footer>
    </div>
  );
}
