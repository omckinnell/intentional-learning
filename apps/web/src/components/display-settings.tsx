"use client";

import { useRef, useSyncExternalStore } from "react";

import {
  DEFAULT_DISPLAY,
  DISPLAY_KEY,
  applyDisplay,
  type Display,
  type Spacing,
  type TextSize,
  type Theme,
} from "@/lib/display";

const CHANGED = "display-changed";

function read(): string | null {
  try {
    return localStorage.getItem(DISPLAY_KEY);
  } catch {
    return null;
  }
}

function subscribe(onChange: () => void): () => void {
  window.addEventListener(CHANGED, onChange);
  window.addEventListener("storage", onChange);
  return () => {
    window.removeEventListener(CHANGED, onChange);
    window.removeEventListener("storage", onChange);
  };
}

function parse(raw: string | null): Display {
  try {
    return { ...DEFAULT_DISPLAY, ...(raw ? (JSON.parse(raw) as Partial<Display>) : {}) };
  } catch {
    return DEFAULT_DISPLAY;
  }
}

/** Theme, text size and spacing (D-068), like a reading app's "Aa" panel. Saved on this device. */
export function DisplaySettings() {
  const display = parse(useSyncExternalStore(subscribe, read, () => null));
  const set = (change: Partial<Display>) => {
    const next = { ...display, ...change };
    try {
      localStorage.setItem(DISPLAY_KEY, JSON.stringify(next));
    } catch {}
    applyDisplay(next);
    window.dispatchEvent(new Event(CHANGED));
  };

  return (
    <div className="flex flex-col gap-5">
      <Choice
        label="Theme"
        options={[
          ["auto", "Auto"],
          ["paper", "Paper"],
          ["night", "Night"],
        ]}
        value={display.theme}
        onChange={(theme) => set({ theme: theme as Theme })}
        hint={display.theme === "auto" ? "Follows your device's light or dark setting." : undefined}
      />
      <Choice
        label="Text size"
        options={[
          ["s", "A"],
          ["m", "A"],
          ["l", "A"],
          ["xl", "A"],
        ]}
        sizes={["text-[13px]", "text-[16px]", "text-[19px]", "text-[23px]"]}
        value={display.size}
        onChange={(size) => set({ size: size as TextSize })}
      />
      <Choice
        label="Line spacing"
        options={[
          ["normal", "Normal"],
          ["relaxed", "Relaxed"],
        ]}
        value={display.spacing}
        onChange={(spacing) => set({ spacing: spacing as Spacing })}
      />
      <p className="reading-text rounded-[14px] border border-rule bg-surface p-4 font-serif">
        Nature hath made men so equall, in the faculties of body, and mind.
      </p>
    </div>
  );
}

function Choice({
  label,
  options,
  value,
  onChange,
  hint,
  sizes,
}: {
  label: string;
  options: [string, string][];
  value: string;
  onChange: (value: string) => void;
  hint?: string;
  sizes?: string[];
}) {
  return (
    <fieldset className="flex flex-col gap-2">
      <legend className="mb-2 text-[13px] font-semibold tracking-[0.04em] text-ink-muted uppercase">{label}</legend>
      <div className="flex gap-1 rounded-full bg-neutral-wash p-1">
        {options.map(([id, name], i) => (
          <label
            key={id}
            className={`flex min-h-11 flex-1 cursor-pointer items-center justify-center rounded-full font-medium has-focus-visible:outline-2 has-focus-visible:outline-accent ${
              sizes ? `font-serif ${sizes[i]}` : "text-[14px]"
            } ${value === id ? "bg-surface text-accent-deep shadow-[0_1px_3px_rgba(0,0,0,0.15)] ring-1 ring-rule-strong" : "text-ink-muted"}`}
          >
            <input type="radio" name={label} checked={value === id} onChange={() => onChange(id)} className="sr-only" />
            <span className={sizes ? "sr-only" : undefined}>{sizes ? `${label} ${id}` : name}</span>
            {sizes && <span aria-hidden="true">{name}</span>}
          </label>
        ))}
      </div>
      {hint && <p className="text-[13px] text-ink-muted">{hint}</p>}
    </fieldset>
  );
}

/** The reader's "Aa" button: display settings in a sheet, without leaving the text. */
export function DisplayButton() {
  const dialog = useRef<HTMLDialogElement>(null);
  return (
    <>
      <button
        type="button"
        aria-label="Display settings"
        onClick={() => dialog.current?.showModal()}
        className="flex min-h-11 min-w-11 items-center justify-center font-serif text-[17px] font-semibold text-accent"
      >
        Aa
      </button>
      <dialog
        ref={dialog}
        aria-label="Display settings"
        className="fixed inset-x-0 top-auto bottom-0 m-0 max-h-[85dvh] w-full max-w-none overflow-y-auto rounded-t-2xl border border-rule bg-surface text-ink backdrop:bg-ink/30 sm:inset-x-auto sm:top-1/2 sm:bottom-auto sm:left-1/2 sm:max-w-md sm:-translate-x-1/2 sm:-translate-y-1/2 sm:rounded-2xl"
      >
        <div className="flex flex-col gap-4 px-5 pt-4 pb-6">
          <div className="flex items-center justify-between">
            <h2 className="text-[15px] font-semibold">Display</h2>
            <button type="button" onClick={() => dialog.current?.close()} className="min-h-11 px-1 text-[14px] font-medium text-accent">
              Done
            </button>
          </div>
          <DisplaySettings />
        </div>
      </dialog>
    </>
  );
}
