import {loadFont} from '@remotion/fonts';
import {staticFile} from 'remotion';

export const MONT = 'Montserrat';
for (const w of ['300', '400', '600', '800', '900']) {
  loadFont({family: MONT, url: staticFile(`fonts/montserrat-latin-${w}-normal.woff2`), weight: w});
}
// Devanagari (Hindi) text: Mukta, SIL Open Font License (via @fontsource/mukta)
export const MUKTA = 'Mukta';
for (const w of ['400', '600', '700', '800']) {
  loadFont({family: MUKTA, url: staticFile(`fonts/mukta-devanagari-${w}-normal.woff2`), weight: w, unicodeRange: 'U+0900-097F, U+1CD0-1CF9, U+200C-200D, U+20A8, U+20B9, U+25CC, U+A830-A839, U+A8E0-A8FF'});
  loadFont({family: MUKTA, url: staticFile(`fonts/mukta-latin-${w}-normal.woff2`), weight: w, unicodeRange: 'U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+2000-206F, U+2074, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD'});
}
export const HI = MUKTA;
