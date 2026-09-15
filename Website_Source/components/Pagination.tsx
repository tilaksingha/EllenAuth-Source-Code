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
    const start = total === 0 ? 0 : (page - 1) * pageSize + 1;
    const end = Math.min(page * pageSize, total);
    return (
      <div className={`flex flex-col sm:flex-row items-center justify-between gap-3 px-4 h-[52px] bg-[#111113] border border-zinc-800 rounded-[12px] ${className}`}>
        <span className="text-[13px] tracking-[-0.01em] text-zinc-500">
          {total === 0 ? "No results" : `Showing ${start}–${end} of ${total}`}
          <span className="ml-2 text-zinc-600">• Page {page} of {totalPages}</span>
        </span>
        <div className="flex items-center gap-1.5">
          <button
            disabled={page <= 1}
            onClick={() => onPageChange(page - 1)}
            className="h-8 px-3 rounded-[9px] bg-zinc-900 hover:bg-zinc-800 border border-zinc-800 text-[12.5px] font-[500] disabled:opacity-40 disabled:cursor-not-allowed flex items-center gap-1 transition"
          >
            <ChevronLeft size={13} /> Previous
          </button>
          <button
            disabled={page >= totalPages}
            onClick={() => onPageChange(page + 1)}
            className="h-8 px-3 rounded-[9px] bg-zinc-900 hover:bg-zinc-800 border border-zinc-800 text-[12.5px] font-[500] disabled:opacity-40 disabled:cursor-not-allowed flex items-center gap-1 transition"
          >
            Next <ChevronRight size={13} />
          </button>
        </div>
      </div>
    );
  }

  const start = (page - 1) * pageSize + 1;
  const end = Math.min(page * pageSize, total);

  const getVisiblePages = (): number[] => {
    if (totalPages <= 5) return Array.from({ length: totalPages }, (_, i) => i + 1);
    let startPage = Math.max(1, page - 2);
    let endPage = Math.min(totalPages, startPage + 4);
    if (endPage - startPage < 4) startPage = Math.max(1, endPage - 4);
    return Array.from({ length: endPage - startPage + 1 }, (_, i) => startPage + i);
  };
  const visible = getVisiblePages();

  return (
    <div className={`flex flex-col lg:flex-row items-center justify-between gap-3 px-4 py-3 bg-[#111113] border border-zinc-800 rounded-[12px] ${className}`}>
      <div className="text-[13px] tracking-[-0.01em] text-zinc-500 text-center lg:text-left">
        <span className="font-[500] text-zinc-300">
          {total === 0 ? "No results" : `Showing ${start}–${end} of ${total}`}
        </span>
        <span className="mx-2 text-zinc-700 hidden sm:inline">•</span>
        <span className="text-[12.5px] text-zinc-500 block sm:inline">Page {page} of {totalPages}</span>
      </div>

      <div className="flex items-center gap-1.5 flex-wrap justify-center">
        <button
          disabled={page <= 1}
          onClick={() => onPageChange(page - 1)}
          className="h-8 px-3 rounded-[9px] bg-zinc-900 hover:bg-zinc-800 border border-zinc-800 text-[12.5px] font-[500] disabled:opacity-40 disabled:cursor-not-allowed flex items-center gap-1 transition"
        >
          <ChevronLeft size={13} /> Previous
        </button>

        <div className="flex items-center gap-1 mx-1">
          {visible[0] > 1 && (
            <>
              <button
                onClick={() => onPageChange(1)}
                className={`w-8 h-8 rounded-[9px] text-[12.5px] font-[600] border transition ${
                  page === 1 ? "bg-[#BE123C] text-white border-[#BE123C]" : "bg-zinc-900 hover:bg-zinc-800 border-zinc-800 text-zinc-400"
                }`}
              >
                1
              </button>
              {visible[0] > 2 && <span className="px-1 text-zinc-600 text-xs">…</span>}
            </>
          )}
          {visible.map((p) => (
            <button
              key={p}
              onClick={() => onPageChange(p)}
              className={`w-8 h-8 rounded-[9px] text-[12.5px] font-[600] border transition ${
                p === page
                  ? "bg-[#BE123C] text-white border-[#BE123C] shadow-sm"
                  : "bg-zinc-900 hover:bg-zinc-800 border-zinc-800 text-zinc-400 hover:text-zinc-200"
              }`}
            >
              {p}
            </button>
          ))}
          {visible[visible.length - 1] < totalPages && (
            <>
              {visible[visible.length - 1] < totalPages - 1 && <span className="px-1 text-zinc-600 text-xs">…</span>}
              <button
                onClick={() => onPageChange(totalPages)}
                className={`w-8 h-8 rounded-[9px] text-[12.5px] font-[600] border transition ${
                  page === totalPages ? "bg-[#BE123C] text-white border-[#BE123C]" : "bg-zinc-900 hover:bg-zinc-800 border-zinc-800 text-zinc-400"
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
          className="h-8 px-3 rounded-[9px] bg-zinc-900 hover:bg-zinc-800 border border-zinc-800 text-[12.5px] font-[500] disabled:opacity-40 disabled:cursor-not-allowed flex items-center gap-1 transition"
        >
          Next <ChevronRight size={13} />
        </button>
      </div>
    </div>
  );
}
