import { NextResponse, type NextRequest } from "next/server";

// Routes that require a session. The Next middleware gates navigation; the API
// independently enforces JWT auth on every request.
const PROTECTED = ["/dashboard", "/scans", "/patients", "/reports", "/analytics", "/admin", "/profile", "/settings"];

export function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl;
  const hasSession = request.cookies.has("rq_session");
  const isProtected = PROTECTED.some((p) => pathname === p || pathname.startsWith(`${p}/`));

  if (isProtected && !hasSession) {
    const url = request.nextUrl.clone();
    url.pathname = "/login";
    url.searchParams.set("next", pathname);
    return NextResponse.redirect(url);
  }

  if (pathname === "/login" && hasSession) {
    const url = request.nextUrl.clone();
    url.pathname = "/dashboard";
    return NextResponse.redirect(url);
  }

  return NextResponse.next();
}

export const config = {
  matcher: [
    "/dashboard/:path*",
    "/scans/:path*",
    "/patients/:path*",
    "/reports/:path*",
    "/analytics/:path*",
    "/admin/:path*",
    "/profile",
    "/settings",
    "/login",
  ],
};
