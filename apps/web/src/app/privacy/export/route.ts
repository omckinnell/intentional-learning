import { NextResponse } from "next/server";

import { exportAccount } from "@/lib/api";
import { readerAccessToken } from "@/lib/supabase/token";

/** Everything we hold about the signed-in reader, as a JSON file (D-058, PRD §13). */
export async function GET(request: Request) {
  const token = await readerAccessToken();
  if (!token) return NextResponse.redirect(new URL("/sign-in", request.url));
  const response = await exportAccount(token);
  if (!response.ok) return new NextResponse("Couldn't export just now.", { status: 502 });
  return new NextResponse(response.body, {
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Content-Disposition": 'attachment; filename="intentional-learning-data.json"',
    },
  });
}
