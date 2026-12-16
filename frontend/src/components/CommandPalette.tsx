"use client";

import { useEffect, useRef, useState } from "react";

interface CommandItem {
  id: string;
  num: string;
  label: string;
  hint: string;
}

interface CommandPaletteProps {
  open: boolean;
  items: CommandItem[];
  onClose: () => void;
  onSelect: (id: string) => void;
}

export function CommandPalette({ open, items, onClose, onSelect }: CommandPaletteProps) {
  const [query, setQuery] = useState("");
  const [activeIdx, setActiveIdx] = useState(0);
  const inputRef = useRef<HTMLInputElement>(null);
  const prevFocusRef = useRef<HTMLElement | null>(null);

  const filtered = items.filter(
    (item) =>
      item.label.toLowerCase().includes(query.toLowerCase()) ||
      item.hint.toLowerCase().includes(query.toLowerCase())
  );

  useEffect(() => {
    if (open) {
      prevFocusRef.current = document.activeElement as HTMLElement | null;
      setQuery("");
      setActiveIdx(0);
      setTimeout(() => inputRef.current?.focus(), 10);
    } else if (prevFocusRef.current) {
      prevFocusRef.current.focus();
      prevFocusRef.current = null;
    }
  }, [open]);

  if (!open) return null;

  function handleKeyDown(e: React.KeyboardEvent) {
    if (e.key === "Escape") {
      e.preventDefault();
      onClose();
    } else if (e.key === "ArrowDown") {
      e.preventDefault();
      setActiveIdx((i) => (filtered.length ? (i + 1) % filtered.length : 0));
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      setActiveIdx((i) => (filtered.length ? (i - 1 + filtered.length) % filtered.length : 0));
    } else if (e.key === "Enter" && filtered[activeIdx]) {
      e.preventDefault();
      onSelect(filtered[activeIdx].id);
      onClose();
    }
  }

  return (
    <div
      className="fixed inset-0 z-50 bg-black/30 flex items-start justify-center pt-24 p-4"
      onClick={onClose}
      role="dialog"
      aria-modal="true"
      aria-label="Command Palette"
    >
      <div
        className="w-full max-w-lg bg-[var(--pui-surface)] border border-[var(--pui-border-strong)] shadow-xl"
        onClick={(e) => e.stopPropagation()}
        onKeyDown={handleKeyDown}
      >
        <div className="p-3 border-b border-[var(--pui-border)] flex items-center gap-2">
          <span className="text-[11px] font-mono text-[var(--pui-accent)]">⌘K</span>
          <input
            ref={inputRef}
            type="text"
            value={query}
            onChange={(e) => {
              setQuery(e.target.value);
              setActiveIdx(0);
            }}
            placeholder="Jump to workspace section..."
            aria-label="Search commands"
            className="flex-1 text-sm bg-transparent focus:outline-none"
          />
          <button
            type="button"
            onClick={onClose}
            className="text-[10px] font-mono px-1.5 py-0.5 border border-[var(--pui-border)] text-[var(--pui-text-muted)]"
          >
            ESC
          </button>
        </div>
        <div className="divide-y divide-[var(--pui-border)] max-h-72 overflow-auto">
          {filtered.length === 0 ? (
            <div className="p-4 text-xs text-[var(--pui-text-muted)]">No matching workspace sections.</div>
          ) : (
            filtered.map((item, idx) => (
              <button
                key={item.id}
                type="button"
                onClick={() => {
                  onSelect(item.id);
                  onClose();
                }}
                className={`w-full text-left px-4 py-3 text-xs flex items-center justify-between ${
                  idx === activeIdx ? "bg-[var(--pui-bg)] border-l-2 border-l-[var(--pui-accent)]" : ""
                }`}
              >
                <div className="flex items-center gap-3">
                  <span className="font-mono text-[10px] text-[var(--pui-accent)]">{item.num}</span>
                  <span className="font-medium">{item.label}</span>
                </div>
                <span className="text-[11px] text-[var(--pui-text-muted)]">{item.hint}</span>
              </button>
            ))
          )}
        </div>
      </div>
    </div>
  );
}
