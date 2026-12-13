"use client";

import { useEffect, useRef, useState } from "react";
import { usePathname } from "next/navigation";
import styles from "./SignalStartup.module.css";

// Bundled PNGs from https://flagcdn.com/.
const flags = "in jp br fr za ca kr se mx sg gb ke ch vn ar de ng au id it nz cl es pl eg us no my tr ph ma fi co gh th ie".split(" ");
const sessionKey = "signal-v2-startup-seen";
const fullTurn = 2 * Math.PI;

export default function SignalStartup() {
  const pathname = usePathname();
  const dialog = useRef<HTMLDialogElement>(null);
  const orbit = useRef<HTMLDivElement>(null);
  const dismissed = useRef(false);
  const [open, setOpen] = useState(false);

  function dismiss() {
    dismissed.current = true;
    try {
      sessionStorage.setItem(sessionKey, "1");
    } catch {
      // Keep the in-memory preference when browser storage is unavailable.
    }
    setOpen(false);
  }

  useEffect(() => {
    if (pathname !== "/" || dismissed.current) return;
    try {
      if (sessionStorage.getItem(sessionKey)) return;
    } catch {
      // A private or restricted session can still show the introduction.
    }
    setOpen(true);
  }, [pathname]);

  useEffect(() => {
    if (!open) return;
    const panel = dialog.current;
    const ring = orbit.current;
    if (!panel || !ring) return;

    panel.showModal();
    const cards = Array.from(ring.children) as HTMLElement[];
    const motion = window.matchMedia("(prefers-reduced-motion: reduce)");
    let frame = 0;
    let startedAt = 0;

    function draw(at: number) {
      startedAt ||= at;
      const phase = motion.matches ? 0 : ((at - startedAt) / 42_000) * fullTurn;
      cards.forEach((card, index) => {
        const angle = (index / cards.length) * fullTurn + phase;
        const depth = (Math.sin(angle) + 1) / 2;
        card.style.left = `${50 + Math.cos(angle) * 46}%`;
        card.style.top = `${50 + Math.sin(angle) * 42}%`;
        card.style.transform = `translate(-50%, -50%) perspective(440px) rotateY(${Math.sin(angle) * 69}deg) rotateZ(${Math.cos(angle) * 8}deg) scale(${0.68 + depth * 0.32})`;
        card.style.opacity = String(0.43 + depth * 0.54);
        card.style.zIndex = String(Math.round(depth * 100));
      });
      if (!motion.matches) frame = requestAnimationFrame(draw);
    }

    function restart() {
      cancelAnimationFrame(frame);
      startedAt = 0;
      draw(performance.now());
    }

    restart();
    motion.addEventListener("change", restart);
    return () => {
      cancelAnimationFrame(frame);
      motion.removeEventListener("change", restart);
      if (panel.open) panel.close();
    };
  }, [open]);

  if (!open) return null;

  return (
    <dialog
      ref={dialog}
      className={styles.startup}
      aria-labelledby="signal-startup-title"
      onCancel={(event) => {
        event.preventDefault();
        dismiss();
      }}
    >
      <div className={styles.stage}>
        <div className={styles.orbit} ref={orbit} aria-hidden="true">
          {flags.map((code) => (
            // The file is a small bundled asset. The CSS orbit controls its rendered size.
            // eslint-disable-next-line @next/next/no-img-element
            <img className={styles.flag} key={code} src={`/flags/${code}.png`} alt="" draggable={false} />
          ))}
        </div>

        <div className={styles.center}>
          <div className={styles.mark} aria-hidden="true"><span /></div>
          <h1 id="signal-startup-title" className={styles.wordmark}>
            SIGNAL <span>2.0</span>
          </h1>
          <p className={styles.description}>Global events, business context, and geopolitical risk.</p>
          <button type="button" className={styles.enter} onClick={dismiss} autoFocus>
            Enter workspace <span className={styles.arrow} aria-hidden="true" />
          </button>
        </div>
      </div>
    </dialog>
  );
}
