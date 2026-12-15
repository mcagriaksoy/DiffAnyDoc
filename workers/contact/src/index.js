const ALLOWED_ORIGINS = new Set([
  "https://diffanydoc.com",
  "https://www.diffanydoc.com",
  "http://localhost:8000",
  "http://127.0.0.1:8000",
]);

const MAX_BODY_BYTES = 32 * 1024;
const RATE_LIMIT_MAX = 3;
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

function corsHeaders(origin) {
  const allowOrigin = origin && ALLOWED_ORIGINS.has(origin) ? origin : "https://diffanydoc.com";
  return {
    "Access-Control-Allow-Origin": allowOrigin,
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type, Accept",
    "Access-Control-Max-Age": "86400",
    "Vary": "Origin",
  };
}

function jsonResponse(payload, status, origin) {
  return new Response(JSON.stringify(payload), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "no-store",
      ...corsHeaders(origin),
    },
  });
}

function escapeHtml(str) {
  return str
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

async function hashClientIp(ip) {
  const daySalt = new Date().toISOString().slice(0, 10);
  const data = new TextEncoder().encode(`dad-contact:${daySalt}:${ip}`);
  const digest = await crypto.subtle.digest("SHA-256", data);
  return Array.from(new Uint8Array(digest))
    .slice(0, 16)
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
}

async function parseSubmission(request) {
  const contentLength = Number(request.headers.get("content-length") || "0");
  if (contentLength > MAX_BODY_BYTES) {
    return { error: "Payload too large", status: 413 };
  }

  const contentType = (request.headers.get("content-type") || "").toLowerCase();
  if (contentType.includes("application/json")) {
    const raw = await request.text();
    if (raw.length > MAX_BODY_BYTES) {
      return { error: "Payload too large", status: 413 };
    }
    const body = JSON.parse(raw);
    return {
      name: String(body.name || "").trim(),
      email: String(body.email || "").trim(),
      topic: String(body.topic || "General").trim(),
      message: String(body.message || "").trim(),
      honeypot: String(body._hp || body.website || "").trim(),
    };
  }

  if (
    contentType.includes("multipart/form-data") ||
    contentType.includes("application/x-www-form-urlencoded")
  ) {
    const form = await request.formData();
    return {
      name: String(form.get("name") || "").trim(),
      email: String(form.get("email") || "").trim(),
      topic: String(form.get("topic") || "General").trim(),
      message: String(form.get("message") || "").trim(),
      honeypot: String(form.get("_hp") || form.get("website") || "").trim(),
    };
  }

  return { error: "Unsupported Content-Type", status: 415 };
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const origin = request.headers.get("Origin") || "";

    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers: corsHeaders(origin) });
    }

    if (request.method === "GET" && url.pathname === "/health") {
      return jsonResponse({ ok: true, service: "diffanydoc-contact" }, 200, origin);
    }

    if (request.method !== "POST" || (url.pathname !== "/" && url.pathname !== "/contact")) {
      return jsonResponse({ ok: false, error: "Method or path not allowed" }, 405, origin);
    }

    if (origin && !ALLOWED_ORIGINS.has(origin)) {
      console.error(JSON.stringify({ message: "blocked_origin", origin }));
      return jsonResponse({ ok: false, error: "Forbidden origin" }, 403, origin);
    }

    let parsed;
    try {
      parsed = await parseSubmission(request);
    } catch (err) {
      console.error(
        JSON.stringify({
          message: "invalid_request_body",
          error: err instanceof Error ? err.message : String(err),
        })
      );
      return jsonResponse({ ok: false, error: "Invalid request payload" }, 400, origin);
    }

    if (parsed.error) {
      return jsonResponse({ ok: false, error: parsed.error }, parsed.status, origin);
    }

    // Silent drop for bots filling the hidden honeypot input
    if (parsed.honeypot.length > 0) {
      console.log(JSON.stringify({ message: "honeypot_triggered" }));
      return jsonResponse({ ok: true }, 200, origin);
    }

    const { name, email, topic, message } = parsed;
    if (!name || name.length > 120) {
      return jsonResponse({ ok: false, error: "Invalid name" }, 400, origin);
    }
    if (!email || email.length > 180 || !EMAIL_RE.test(email)) {
      return jsonResponse({ ok: false, error: "Invalid email address" }, 400, origin);
    }
    if (!topic || topic.length > 120) {
      return jsonResponse({ ok: false, error: "Invalid topic" }, 400, origin);
    }
    if (!message || message.length < 3 || message.length > 5000) {
      return jsonResponse({ ok: false, error: "Invalid message length" }, 400, origin);
    }

    const clientIp = request.headers.get("CF-Connecting-IP") || "0.0.0.0";
    const ipHash = await hashClientIp(clientIp);
    const country = request.headers.get("CF-IPCountry") || "";
    const userAgent = (request.headers.get("User-Agent") || "").slice(0, 240);

    // Rate limit per anonymized IP hash (max 3 requests per 15 minutes)
    const rateRow = await env.DB.prepare(
      "SELECT COUNT(*) AS cnt FROM contact_messages WHERE ip_hash = ? AND created_at > datetime('now', '-15 minutes')"
    )
      .bind(ipHash)
      .first();

    if (rateRow && Number(rateRow.cnt) >= RATE_LIMIT_MAX) {
      console.log(JSON.stringify({ message: "rate_limited", ip_hash: ipHash }));
      return jsonResponse(
        { ok: false, error: "Too many messages sent recently. Please try again later." },
        429,
        origin
      );
    }

    const id = crypto.randomUUID();
    const createdAt = new Date().toISOString().replace("T", " ").slice(0, 19);

    await env.DB.prepare(
      `INSERT INTO contact_messages
        (id, created_at, name, email, topic, message, ip_hash, country, user_agent, email_status)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`
    )
      .bind(id, createdAt, name, email, topic, message, ipHash, country, userAgent, "stored")
      .run();

    // Attempt native Cloudflare Email Sending if domain is active/onboarded
    let emailStatus = "stored_d1_only";
    if (env.EMAIL && typeof env.EMAIL.send === "function") {
      try {
        const fromAddr = env.FROM_EMAIL || "contact@diffanydoc.com";
        const toAddr = env.TO_EMAIL || "organicmehmet@gmail.com";
        const plainText = [
          `New DiffAnyDoc contact inquiry (${id})`,
          `Time (UTC): ${createdAt}`,
          `Name: ${name}`,
          `Email: ${email}`,
          `Topic: ${topic}`,
          `Country: ${country || "n/a"}`,
          "",
          message,
        ].join("\n");

        const htmlBody = [
          `<div style="font-family:system-ui,-apple-system,sans-serif;font-size:14px;line-height:1.5;color:#1d1d20;">`,
          `<h2 style="margin:0 0 12px;font-size:16px;">DiffAnyDoc Contact: ${escapeHtml(topic)}</h2>`,
          `<p style="margin:0 0 4px;"><strong>Name:</strong> ${escapeHtml(name)}</p>`,
          `<p style="margin:0 0 4px;"><strong>Email:</strong> <a href="mailto:${escapeHtml(email)}">${escapeHtml(email)}</a></p>`,
          `<p style="margin:0 0 12px;color:#5e646e;font-size:12px;">ID: ${escapeHtml(id)} · UTC: ${escapeHtml(createdAt)} · Country: ${escapeHtml(country || "n/a")}</p>`,
          `<pre style="white-space:pre-wrap;background:#f2f2f4;padding:12px;border-radius:6px;font-family:inherit;">${escapeHtml(message)}</pre>`,
          `</div>`,
        ].join("");

        const sendRes = await env.EMAIL.send({
          to: toAddr,
          from: { email: fromAddr, name: "DiffAnyDoc Contact" },
          replyTo: { email, name },
          subject: `[DiffAnyDoc] ${topic} — ${name}`,
          text: plainText,
          html: htmlBody,
        });
        emailStatus = `sent:${sendRes?.messageId || "ok"}`;
      } catch (err) {
        const code = err && typeof err === "object" && "code" in err ? err.code : "ERR";
        emailStatus = `d1_saved_email_pending:${code}`;
        console.log(
          JSON.stringify({
            message: "email_send_skipped_or_pending",
            id,
            code,
            detail: err instanceof Error ? err.message : String(err),
          })
        );
      }

      await env.DB.prepare("UPDATE contact_messages SET email_status = ? WHERE id = ?")
        .bind(emailStatus, id)
        .run();
    }

    console.log(
      JSON.stringify({
        message: "contact_message_stored",
        id,
        topic,
        country,
        email_status: emailStatus,
      })
    );

    return jsonResponse({ ok: true, id }, 200, origin);
  },
};
