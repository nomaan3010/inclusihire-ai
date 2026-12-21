import { createServerClient } from "@supabase/ssr";
import { cookies } from "next/headers";

export async function createClient() {
  const store = await cookies();
  const url = process.env.NEXT_PUBLIC_SUPABASE_URL;
  const key = process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY;
  if (!url || !key) throw new Error("Supabase public URL and publishable key are required.");
  return createServerClient(url, key, {
    cookies: {
      getAll: () => store.getAll(),
      setAll(items: { name: string; value: string; options: Parameters<typeof store.set>[2] }[]) {
        try { items.forEach(({ name, value, options }) => store.set(name, value, options)); }
        catch { /* Middleware refreshes cookies for Server Components. */ }
      },
    },
  });
}
