import React, { useState, useEffect } from "react";
import { Download, Mail } from "lucide-react";

export function Code({ api, purpose }) {
  const [msg, set] = useState(""),
    [pending, lock] = useState(false);
  async function send(x) {
    const input = x.currentTarget.form.elements.email;
    if (!input.reportValidity()) return;
    lock(true);
    try {
      const r = await api("code/", { email: input.value, purpose });
      set(
        r.local
          ? "Local demo: check the newest message in the project’s .mail folder."
          : purpose === "register"
            ? "New email? Check your inbox for a code valid for 10 minutes. Already registered? Log in or use Forgot password."
            : "If this email has an active account, check your inbox for a reset code valid for 10 minutes.",
      );
    } catch (e) {
      set(e.message);
    } finally {
      lock(false);
    }
  }
  return (
    <>
      <button
        className="sendCode"
        type="button"
        onClick={send}
        disabled={pending}
      >
        <Mail />
        {pending ? "Sending…" : "Send verification code"}
      </button>
      {msg && <p role="status">{msg}</p>}
      <label>
        Verification code
        <input
          autoComplete="one-time-code"
          name="code"
          required
          pattern="[0-9]{6}"
          maxLength="6"
          inputMode="numeric"
          placeholder="6 digits"
        />
      </label>
    </>
  );
}

export function TicketFiles({ id }) {
  const [url, set] = useState(""),
    [error, fail] = useState("");
  async function fetchFile(kind) {
    const response = await fetch("/api/tickets/" + id + "/" + kind + "/", {
      headers: { Authorization: "Bearer " + sessionStorage.jwt },
    });
    if (!response.ok)
      throw Error(
        "Ticket unavailable. Refresh the page and check your booking.",
      );
    return URL.createObjectURL(await response.blob());
  }
  useEffect(() => {
    let alive = true,
      src;
    fetchFile("qr")
      .then((u) => {
        if (alive) {
          src = u;
          set(u);
        } else URL.revokeObjectURL(u);
      })
      .catch((e) => fail(e.message));
    return () => {
      alive = false;
      if (src) URL.revokeObjectURL(src);
    };
  }, [id]);
  async function download() {
    try {
      const a = document.createElement("a");
      a.href = await fetchFile("pdf");
      a.download = "Stagepass-" + id + ".pdf";
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 30000);
    } catch (e) {
      fail(e.message);
    }
  }
  return (
    <div className="ticketFiles">
      {url && <img alt="Scan to verify reservation" src={url} />}
      <button type="button" onClick={download}>
        <Download />
        Download PDF ticket
      </button>
      {error && <p>{error}</p>}
    </div>
  );
}

export async function pay(api, event, quantity) {
  const order = await api("checkout/", { event, quantity });
  if (!window.Razorpay)
    await new Promise((resolve, reject) => {
      const script = document.createElement("script");
      script.src = "https://checkout.razorpay.com/v1/checkout.js";
      script.onload = resolve;
      script.onerror = () => reject(Error("Could not load Razorpay."));
      document.head.appendChild(script);
    });
  const proof = await new Promise((resolve, reject) => {
    const checkout = new window.Razorpay({
      ...order,
      currency: "INR",
      name: "Stagepass",
      description: "Test payment",
      handler: resolve,
      modal: { ondismiss: () => reject(Error("Checkout closed.")) },
    });
    checkout.on("payment.failed", () => reject(Error("Test payment failed.")));
    checkout.open();
  });
  return api("checkout/verify/", proof);
}
