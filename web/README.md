# InclusiHire AI — Web platform foundation

This directory is the independent Next.js application. It is separate from the legacy Streamlit implementation at the repository root and uses the dedicated InclusiHire Supabase project in Mumbai.

## Local setup

1. Copy .env.example to .env.local.
2. Set NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY to the publishable key from the InclusiHire Supabase project. Never use a service-role key in this app.
3. Run npm install and npm run dev from this directory.
4. Open http://localhost:3000.

## Authentication URLs

For local development, add http://localhost:3000/auth/callback to Supabase Auth's allowed redirect URLs. Before production, set the Supabase Site URL to the final web-app domain and add its /auth/callback URL. Do not use the legacy Streamlit URL.

## Environment

- NEXT_PUBLIC_SUPABASE_URL: dedicated InclusiHire project URL.
- NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY: dedicated project's publishable key.
- GEMINI_API_KEY: server-only secret for the future audit API.
- GEMINI_MODEL: server-only model identifier after confirming the currently supported Gemini model.

## Security

No service-role key is used. Server actions verify the authenticated user before creating a workspace. Company and audit data access remains subject to Supabase Row Level Security. The homepage's report panel is illustrative and clearly labelled. AI outputs are decision-support material and require human review.
