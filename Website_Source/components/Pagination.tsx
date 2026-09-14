"use client";
import { ChevronLeft, ChevronRight } from "lucide-react";

type Props = {
  page: number;
  totalPages: number;
  total: number;
  pageSize: number;
  onPageChange: (page: number) => void;
  className?: string;
};

export function Pagination({ page, totalPages, total, pageSize, onPageChange, className = "" }: Props) {
  if (totalPages <= 1 && total <= pageSize) {
    // Still show showing text but no page buttons if only 1 page
    const start = total === 0 ? 0 : (page - 1) * pageSize + 1;
    const end = Math.min(page * pageSize, total);
    return (
      <div className={`flex flex-col sm:flex-row items-center justify-between gap-3 p-4 glass rounded-xl font-outfit ${className}`}>
        <span className="text-sm text-[var(--text)]/60 font-outfit">
          {total === 0 ? "No results" : `Showing ${start}-${end} of ${total}`}
          <span className="hidden sm:inline"> • </span>
          <span className="block sm:inline text-xs">Page {page} of {totalPages}</span>
        </span>
        <div className="flex items-center gap-1">
          <button
            disabled={page <= 1}
            onClick={() => onPageChange(page - 1)}
            className="px-3 py-2 rounded-xl bg-[var(--glass)] hover:bg-[var(--bg-soft)] border border-[var(--border)] text-xs font-medium disabled:opacity-40 disabled:cursor-not-allowed flex items-center gap-1 font-outfit transition"
          >
            <ChevronLeft size={14} /> Previous
          </button>
          <button
            disabled={page >= totalPages}
            onClick={() => onPageChange(page + 1)}
            className="px-3 py-2 rounded-xl bg-[var(--glass)] hover:bg-[var(--bg-soft)] border border-[var(--border)] text-xs font-medium disabled:opacity-40 disabled:cursor-not-allowed flex items-center gap-1 font-outfit transition"
          >
            Next <ChevronRight size={14} />
          </button>
        </div>
      </div>
    );
  }

  const start = (page - 1) * pageSize + 1;
  const end = Math.min(page * pageSize, total);

  // Generate visible page numbers (max 5)
  const getVisiblePages = (): number[] => {
    if (totalPages <= 5) return Array.from({ length: totalPages }, (_, i) => i + 1);
    let startPage = Math.max(1, page - 2);
    let endPage = Math.min(totalPages, startPage + 4);
    if (endPage - startPage < 4) startPage = Math.max(1, endPage - 4);
    return Array.from({ length: endPage - startPage + 1 }, (_, i) => startPage + i);
  };
  const visible = getVisiblePages();

  return (
    <div className={`flex flex-col lg:flex-row items-center justify-between gap-4 p-4 glass rounded-xl border border-[var(--border)] font-outfit ${className}`}>
      <div className="text-sm text-[var(--text)]/70 font-outfit text-center lg:text-left">
        <span className="font-medium text-[var(--text)]">
          {total === 0 ? "No results" : `Showing ${start}-${end} of ${total}`}
        </span>
        <span className="mx-2 text-[var(--text)]/30 hidden sm:inline">•</span>
        <span className="text-xs sm:text-sm text-[var(--text)]/60 block sm:inline mt-1 sm:mt-0">
          Page {page} of {totalPages}
        </span>
      </div>

      <div className="flex items-center gap-1.5 flex-wrap justify-center">
        <button
          disabled={page <= 1}
          onClick={() => onPageChange(page - 1)}
          className="px-3.5 py-2 rounded-xl bg-[var(--bg-soft)] hover:bg-[var(--glass)] border border-[var(--border)] text-xs font-semibold disabled:opacity-40 disabled:cursor-not-allowed flex items-center gap-1 font-outfit transition hover:shadow-sm"
        >
          <ChevronLeft size={14} /> Previous
        </button>

        <div className="flex items-center gap-1 mx-1">
          {visible[0] > 1 && (
            <>
              <button
                onClick={() => onPageChange(1)}
                className={`w-9 h-9 rounded-xl text-xs font-semibold border transition font-outfit ${
                  page === 1 ? "bg-gradient-to-r from-brand to-brand-neon text-white border-brand shadow-md" : "bg-[var(--bg-soft)] hover:bg-[var(--glass)] border-[var(--border)] text-[var(--text)]/70"
                }`}
              >
                1
              </button>
              {visible[0] > 2 && <span className="px-1 text-[var(--text)]/30">…</span>}
            </>
          )}
          {visible.map((p) => (
            <button
              key={p}
              onClick={() => onPageChange(p)}
              className={`w-9 h-9 rounded-xl text-xs font-semibold border transition font-outfit ${
                p === page
                  ? "bg-gradient-to-r from-brand to-brand-neon text-white border-brand shadow-md shadow-brand/20 scale-105"
                  : "bg-[var(--bg-soft)] hover:bg-[var(--glass)] border-[var(--border)] text-[var(--text)]/70 hover:text-[var(--text)] hover:shadow-sm"
              }`}
            >
              {p}
            </button>
          ))}
          {visible[visible.length - 1] < totalPages && (
            <>
              {visible[visible.length - 1] < totalPages - 1 && <span className="px-1 text-[var(--text)]/30">…</span>}
              <button
                onClick={() => onPageChange(totalPages)}
                className={`w-9 h-9 rounded-xl text-xs font-semibold border transition font-outfit ${
                  page === totalPages ? "bg-gradient-to-r from-brand to-brand-neon text-white border-brand shadow-md" : "bg-[var(--bg-soft)] hover:bg-[var(--glass)] border-[var(--border)] text-[var(--text)]/70"
                }`}
              >
                {totalPages}
              </button>
            </>
          )}
        </div>

        <button
          disabled={page >= totalPages}
          onClick={() => onPageChange(page + 1)}
          className="px-3.5 py-2 rounded-xl bg-[var(--bg-soft)] hover:bg-[var(--glass)] border border-[var(--border)] text-xs font-semibold disabled:opacity-40 disabled:cursor-not-allowed flex items-center gap-1 font-outfit transition hover:shadow-sm"
        >
          Next <ChevronRight size={14} />
        </button>
      </div>
    </div>
  );
}
