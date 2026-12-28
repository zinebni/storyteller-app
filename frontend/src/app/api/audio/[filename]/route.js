/**
 * frontend/src/app/api/audio/[filename]/route.js
 * ---------------------------------------------------------------------
 * Next.js BFF Audio Streaming Route: GET /api/audio/[filename]
 * Proxies .wav files from Story FastAPI (Port 8000) to the HTML5 <audio>
 * player, forwarding Range headers so seeking/rewinding works smoothly.
 * _____________________________________________________________________
 *1/Récupérer et sécuriser le nom du fichier (lignes 12–13) 
 *2/Transmettre le header Range (pour avancer/reculer dans l'audio) (lignes 15–19)
 *3/Aller chercher le flux audio chez story_api (port 8000) (lignes 21–28)
 *4/Recopier les headers importants et streamer la réponse (lignes 30–39)
*/

import { BACKEND_URLS } from "@/lib/backendClient";

export async function GET(request, { params }) {
  const { filename } = await params;
  const safeName = encodeURIComponent(filename);

  const headers = {};
  const rangeHeader = request.headers.get("range");
  if (rangeHeader) {
    headers["range"] = rangeHeader;
  }

  const upstream = await fetch(`${BACKEND_URLS.STORY_API}/audio/${safeName}`, {
    headers,
    cache: "no-store",
  });

  if (!upstream.ok && upstream.status !== 206) {
    return new Response("Audio file not found", { status: upstream.status });
  }

  const responseHeaders = new Headers();
  for (const key of ["content-type", "content-length", "content-range", "accept-ranges"]) {
    const value = upstream.headers.get(key);
    if (value) responseHeaders.set(key, value);
  }

  return new Response(upstream.body, {
    status: upstream.status,
    headers: responseHeaders,
  });
}
