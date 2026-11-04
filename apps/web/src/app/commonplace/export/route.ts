import { NextResponse } from "next/server";

import { exportCommonplace } from "@/lib/api";
import { readerAccessToken } from "@/lib/supabase/token";

/** The reader's whole commonplace book as a Markdown file to keep (D-055, PRD §13). */
export async function GET(request: Request) {
  const token = await readerAccessToken();
  if (!token) return NextResponse.redirect(new URL("/sign-in", request.url));
  const response = await exportCommonplace(token);
  if (!response.ok) return new NextResponse("Couldn't export just now.", { status: 502 });
  return new NextResponse(response.body, {
    headers: {
      "Content-Type": "text/markdown; charset=utf-8",
      "Content-Disposition": 'attachment; filename="commonplace-book.md"',
    },
  });
}
