import "@fontsource-variable/dm-sans";
import "@fontsource-variable/manrope";
import { lazy, Suspense, type ReactNode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { ApiError } from "./api/client";
import { AuthProvider, useAuth } from "./hooks/auth";
import { Layout } from "./components/layout";
import { Loading, Empty } from "./components/ui";
import { Home, Catalog } from "./pages/catalog";
import { Login, Profile } from "./pages/account";
import {
  Detail,
  Cart,
  Orders,
  OrderDetail,
  Recommendations,
} from "./pages/shop";
import "./style.css";
const Admin = lazy(() => import("./pages/admin"));
const cache = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 60000,
      retry: (count, error) =>
        count < 2 && (!(error instanceof ApiError) || error.status >= 500),
    },
    mutations: { retry: false },
  },
});
function Guard({
  children,
  admin = false,
}: {
  children: ReactNode;
  admin?: boolean;
}) {
  const auth = useAuth();
  if (!auth.ready) return <Loading />;
  if (!auth.user) return <Navigate to="/login" replace />;
  if (admin && auth.user.role !== "admin")
    return (
      <Empty
        title="Admin access required"
        text="This page is for store administrators."
      />
    );
  return children;
}
createRoot(document.getElementById("root")!).render(
  <QueryClientProvider client={cache}>
    <AuthProvider>
      <BrowserRouter>
        <Suspense fallback={<Loading />}>
          <Routes>
            <Route element={<Layout />}>
              <Route index element={<Home />} />
              <Route path="products" element={<Catalog />} />
              <Route path="products/:id" element={<Detail />} />
              <Route path="login" element={<Login key="login" />} />
              <Route
                path="register"
                element={<Login key="register" register />}
              />
              <Route
                path="profile"
                element={
                  <Guard>
                    <Profile />
                  </Guard>
                }
              />
              <Route
                path="cart"
                element={
                  <Guard>
                    <Cart />
                  </Guard>
                }
              />
              <Route
                path="orders"
                element={
                  <Guard>
                    <Orders />
                  </Guard>
                }
              />
              <Route
                path="orders/:id"
                element={
                  <Guard>
                    <OrderDetail />
                  </Guard>
                }
              />
              <Route
                path="recommendations"
                element={
                  <Guard>
                    <Recommendations />
                  </Guard>
                }
              />
              <Route
                path="admin"
                element={
                  <Guard admin>
                    <Admin />
                  </Guard>
                }
              />
              <Route
                path="*"
                element={
                  <Empty
                    title="This page wandered off"
                    text="Head back to the collection to find your next favorite."
                  />
                }
              />
            </Route>
          </Routes>
        </Suspense>
      </BrowserRouter>
    </AuthProvider>
  </QueryClientProvider>,
);
