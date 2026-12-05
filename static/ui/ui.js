// #256: what the control pages draw with – Preact, htm and Preact Signals, kept in static/vendor/ (no build step, no
// CDN). A part imports from here, never from the vendor folder, so an update of the vendored files is one place.
import { h, render, Fragment } from '../vendor/preact.js';
import { useEffect, useMemo, useRef, useState } from '../vendor/preact-hooks.js';
import htm from '../vendor/htm.js';
import { signal, computed, effect, batch, useSignal, useComputed, useSignalEffect } from '../vendor/signals.js';

export const html = htm.bind(h);
export { h, render, Fragment, useEffect, useMemo, useRef, useState, signal, computed, effect, batch, useSignal, useComputed, useSignalEffect };
