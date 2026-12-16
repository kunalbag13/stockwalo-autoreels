import {loadFont} from '@remotion/fonts';
import {staticFile} from 'remotion';

export const MONT = 'Montserrat';
for (const w of ['300', '400', '600', '800', '900']) {
  loadFont({family: MONT, url: staticFile(`fonts/montserrat-latin-${w}-normal.woff2`), weight: w});
}
