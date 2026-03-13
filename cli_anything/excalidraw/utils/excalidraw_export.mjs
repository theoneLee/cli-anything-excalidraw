#!/usr/bin/env node
import fs from "fs";
import path from "path";

const args = process.argv.slice(2);
const getArg = (name, fallback = null) => {
  const idx = args.indexOf(name);
  if (idx === -1 || idx + 1 >= args.length) return fallback;
  return args[idx + 1];
};

const inputPath = getArg("--input");
const outputPath = getArg("--output");
const padding = parseInt(getArg("--padding", "10"), 10);

if (!inputPath || !outputPath) {
  console.error("Usage: excalidraw_export.mjs --input <file> --output <file> [--padding N]");
  process.exit(2);
}

const raw = fs.readFileSync(inputPath, "utf-8");
const data = JSON.parse(raw);
const elements = (data.elements || []).filter((el) => !el?.isDeleted);
const appState = data.appState || {};
const files = data.files || {};

const escapeXml = (value) =>
  String(value)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/\"/g, "&quot;")
    .replace(/'/g, "&apos;");

const coerceNumber = (value, fallback = 0) => {
  const num = Number(value);
  return Number.isFinite(num) ? num : fallback;
};

const computeBounds = (items) => {
  if (!items.length) {
    return { minX: 0, minY: 0, maxX: 0, maxY: 0 };
  }
  let minX = Infinity;
  let minY = Infinity;
  let maxX = -Infinity;
  let maxY = -Infinity;
  for (const el of items) {
    const x = coerceNumber(el.x);
    const y = coerceNumber(el.y);
    const width = Math.abs(coerceNumber(el.width));
    const height = Math.abs(coerceNumber(el.height));
    minX = Math.min(minX, x);
    minY = Math.min(minY, y);
    maxX = Math.max(maxX, x + width);
    maxY = Math.max(maxY, y + height);
  }
  return { minX, minY, maxX, maxY };
};

const toFill = (color) => {
  if (!color || color === "transparent") return "none";
  return color;
};

const elementToSvg = (el) => {
  const stroke = el.strokeColor || "#1e1e1e";
  const strokeWidth = coerceNumber(el.strokeWidth, 1);
  const opacity = Math.max(0, Math.min(1, coerceNumber(el.opacity, 100) / 100));
  const fill = toFill(el.backgroundColor || "transparent");
  const x = coerceNumber(el.x);
  const y = coerceNumber(el.y);
  const width = coerceNumber(el.width);
  const height = coerceNumber(el.height);

  if (el.type === "rectangle") {
    return `<rect x="${x}" y="${y}" width="${width}" height="${height}" fill="${fill}" stroke="${stroke}" stroke-width="${strokeWidth}" opacity="${opacity}" />`;
  }
  if (el.type === "ellipse") {
    const cx = x + width / 2;
    const cy = y + height / 2;
    return `<ellipse cx="${cx}" cy="${cy}" rx="${Math.abs(width / 2)}" ry="${Math.abs(height / 2)}" fill="${fill}" stroke="${stroke}" stroke-width="${strokeWidth}" opacity="${opacity}" />`;
  }
  if (el.type === "line" || el.type === "arrow") {
    const x2 = x + width;
    const y2 = y + height;
    return `<line x1="${x}" y1="${y}" x2="${x2}" y2="${y2}" stroke="${stroke}" stroke-width="${strokeWidth}" opacity="${opacity}" />`;
  }
  if (el.type === "text") {
    const fontSize = coerceNumber(el.fontSize, 20);
    const text = escapeXml(el.text || "");
    const textY = y + fontSize;
    return `<text x="${x}" y="${textY}" font-size="${fontSize}" fill="${stroke}" opacity="${opacity}">${text}</text>`;
  }
  return "";
};

const renderFallbackSvg = () => {
  const { minX, minY, maxX, maxY } = computeBounds(elements);
  const pad = Number.isFinite(padding) ? padding : 10;
  const width = Math.max(1, maxX - minX + pad * 2);
  const height = Math.max(1, maxY - minY + pad * 2);
  const viewX = minX - pad;
  const viewY = minY - pad;

  const parts = [];
  const background = appState.viewBackgroundColor || "#ffffff";
  if (appState.exportBackground !== false) {
    parts.push(
      `<rect x="${viewX}" y="${viewY}" width="${width}" height="${height}" fill="${background}" />`,
    );
  }
  for (const el of elements) {
    const svg = elementToSvg(el);
    if (svg) parts.push(svg);
  }

  return `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="${viewX} ${viewY} ${width} ${height}">${parts.join("")}</svg>`;
};

const tryExcalidrawExport = async () => {
  try {
    const { JSDOM } = await import("jsdom");
    const dom = new JSDOM("<!DOCTYPE html><html><body></body></html>", {
      pretendToBeVisual: true,
    });
    const { window } = dom;

    globalThis.window = window;
    globalThis.document = window.document;
    globalThis.DOMParser = window.DOMParser;
    globalThis.SVGElement = window.SVGElement;
    globalThis.SVGSVGElement = window.SVGSVGElement;
    globalThis.HTMLCanvasElement = window.HTMLCanvasElement;
    globalThis.Image = window.Image;
    globalThis.devicePixelRatio = 1;
    globalThis.self = window;
    globalThis.getComputedStyle = window.getComputedStyle;
    globalThis.requestAnimationFrame =
      window.requestAnimationFrame?.bind(window) ||
      ((cb) => setTimeout(() => cb(Date.now()), 16));
    globalThis.cancelAnimationFrame =
      window.cancelAnimationFrame?.bind(window) ||
      ((id) => clearTimeout(id));
    globalThis.performance = window.performance || globalThis.performance;
    globalThis.HTMLElement = window.HTMLElement;
    globalThis.Element = window.Element;
    globalThis.MutationObserver = window.MutationObserver;
    globalThis.ResizeObserver =
      window.ResizeObserver || class { observe() {} unobserve() {} disconnect() {} };

    if (!globalThis.crypto) {
      globalThis.crypto = {
        getRandomValues: (arr) => {
          for (let i = 0; i < arr.length; i += 1) {
            arr[i] = Math.floor(Math.random() * 256);
          }
          return arr;
        },
      };
    }

    const excalidraw = await import("@excalidraw/excalidraw");
    if (typeof excalidraw.exportToSvg !== "function") {
      return null;
    }

    return await excalidraw.exportToSvg({
      elements,
      appState,
      files,
      exportPadding: padding,
    });
  } catch (err) {
    return null;
  }
};

const svgEl = await tryExcalidrawExport();
const svgContent =
  svgEl && svgEl.outerHTML ? svgEl.outerHTML : renderFallbackSvg();

const outDir = path.dirname(path.resolve(outputPath));
fs.mkdirSync(outDir, { recursive: true });
fs.writeFileSync(outputPath, svgContent, "utf-8");
