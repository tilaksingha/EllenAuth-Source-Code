"use client";

import React, { useEffect, useState } from "react";
import QRCode from "qrcode";
import { Check, Copy, QrCode } from "lucide-react";

interface QRCodeDisplayProps {
  value: string;
  size?: number;
  label?: string;
  copyable?: boolean;
}

export default function QRCodeDisplay({
  value,
  size = 192,
  label = "Scan with Google Authenticator, Authy, or Apple Passwords",
  copyable = true,
}: QRCodeDisplayProps) {
  const [dataUrl, setDataUrl] = useState<string>("");
  const [copied, setCopied] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Pure SVG QR renderer — crisp at any resolution, zero Canvas dependency for display
  const [svg, setSvg] = useState<string>("");
  useEffect(() => {
    if (!value) return;
    let isMounted = true;
    // Prefer SVG string for crisp vector rendering
    (QRCode as any).toString(value, {
      type: "svg",
      errorCorrectionLevel: "M",
      margin: 2,
      width: size,
      color: {
        dark: "#0F172A",
        light: "#FFFFFF",
      },
    }, (err: any, svgStr: string) => {
      if (!isMounted) return;
      if (!err && svgStr) {
        const sized = svgStr.replace("<svg", `<svg width="${size}" height="${size}" style="display:block;border-radius:8px"`);
        setSvg(sized);
        setDataUrl(sized);
        setError(null);
      } else {
        // Fallback to DataURL (Canvas) if SVG fails
        (QRCode as any).toDataURL(value, {
          width: size * 2,
          margin: 2,
          color: { dark: "#0F172A", light: "#FFFFFF" },
          errorCorrectionLevel: "M",
        }, (e2: any, url: string) => {
          if (!isMounted) return;
          if (!e2 && url) {
            setDataUrl(url);
            setSvg("");
            setError(null);
          } else {
            console.error("[QRCode error]", err, e2);
            setError("Failed to generate QR code");
          }
        });
      }
    });
    return () => {
      isMounted = false;
    };
  }, [value, size]);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(value);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch (e) {
      console.error("Copy failed", e);
    }
  };

  return (
    <div className="flex flex-col items-center gap-3 p-4 bg-slate-900/60 border border-slate-800/80 rounded-2xl backdrop-blur-md">
      <div className="relative p-2.5 bg-white rounded-xl shadow-lg shadow-rose-950/20 border border-slate-200">
        {svg ? (
          <div
            style={{ width: size, height: size }}
            className="block rounded-lg select-none overflow-hidden [&_svg]:block"
            dangerouslySetInnerHTML={{ __html: svg }}
          />
        ) : dataUrl && !svg ? (
          <img
            src={dataUrl}
            alt="2FA QR Code"
            width={size}
            height={size}
            className="block rounded-lg select-none"
          />
        ) : error ? (
          <div
            style={{ width: size, height: size }}
            className="flex flex-col items-center justify-center text-xs text-rose-500 font-medium text-center p-2"
          >
            <QrCode className="w-8 h-8 text-rose-400 mb-2 opacity-60" />
            {error}
          </div>
        ) : (
          <div
            style={{ width: size, height: size }}
            className="flex items-center justify-center bg-slate-100 rounded-lg animate-pulse"
          >
            <QrCode className="w-8 h-8 text-slate-400 animate-spin" />
          </div>
        )}
      </div>

      {label && (
        <p className="text-xs text-slate-400 text-center max-w-[240px] leading-relaxed">
          {label}
        </p>
      )}

      {copyable && (
        <button
          type="button"
          onClick={handleCopy}
          className="flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-slate-300 hover:text-white bg-slate-800/80 hover:bg-slate-700/80 border border-slate-700/50 rounded-lg transition-all"
        >
          {copied ? (
            <>
              <Check className="w-3.5 h-3.5 text-emerald-400" />
              <span className="text-emerald-400">URI Copied!</span>
            </>
          ) : (
            <>
              <Copy className="w-3.5 h-3.5 text-slate-400" />
              <span>Copy Authenticator URI</span>
            </>
          )}
        </button>
      )}
    </div>
  );
}
